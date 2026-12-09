import os,time,json
import pika
from distributed.app import db

def run():
    connection=pika.BlockingConnection(pika.URLParameters(os.environ["AMQP_URL"]))
    try:
        ch=connection.channel()
        ch.queue_declare(queue="orders",durable=True)
        ch.confirm_delivery()
        while True:
            with db() as c:
                rows=c.execute("SELECT tenant,id FROM outbox WHERE NOT sent ORDER BY tenant,id LIMIT 32 FOR UPDATE SKIP LOCKED").fetchall()
                for t,i in rows:
                    ch.basic_publish("", "orders",json.dumps([t,i]),pika.BasicProperties(delivery_mode=2),mandatory=True)
                    c.execute("UPDATE outbox SET sent=true WHERE tenant=%s AND id=%s",(t,i))
            method,_,body=ch.basic_get("orders",auto_ack=False)
            if method:
                try:
                    t,i=json.loads(body)
                    with db() as c:
                        c.execute("INSERT INTO processed SELECT tenant,id,amount FROM orders WHERE tenant=%s AND id=%s ON CONFLICT DO NOTHING",(t,i))
                    ch.basic_ack(method.delivery_tag)
                except (ValueError,TypeError):
                    ch.basic_reject(method.delivery_tag,requeue=False)
            else:
                connection.sleep(.2)
    finally:
        connection.close()
if __name__=="__main__":
    run()
