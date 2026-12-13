"""Isolated broker durability probe; run inside the worker container."""
import os
import sys
import time
import pika

QUEUE='portfolio.recovery.probe'
def run(phase):
    connection=pika.BlockingConnection(pika.URLParameters(os.environ['AMQP_URL']))
    try:
        channel=connection.channel()
        channel.queue_declare(queue=QUEUE,durable=True)
        if phase=='seed':
            channel.queue_purge(QUEUE)
            channel.confirm_delivery()
            channel.basic_publish('',QUEUE,b'recovery-probe',pika.BasicProperties(delivery_mode=2),mandatory=True)
            method,_,body=channel.basic_get(QUEUE,auto_ack=False)
            if method is None or body!=b'recovery-probe': raise RuntimeError('missing seed')
            # Closing without acknowledgement returns the message to the queue.
        elif phase=='verify':
            for _ in range(20):
                method,_,body=channel.basic_get(QUEUE,auto_ack=False)
                if method: break
                time.sleep(.25)
            if method is None or body!=b'recovery-probe' or not method.redelivered:
                raise RuntimeError('durable redelivery not observed')
            channel.basic_ack(method.delivery_tag)
            if channel.basic_get(QUEUE,auto_ack=False)[0] is not None:
                raise RuntimeError('unexpected duplicate')
            channel.queue_delete(QUEUE)
        else: raise ValueError('unknown phase')
    finally:
        connection.close()
if __name__=='__main__':
    run(sys.argv[1])
