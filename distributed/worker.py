import os,time,json,logging
from distributed.telemetry import valid_trace
from distributed.spans import span
from contextlib import nullcontext
logger=logging.getLogger('portfolio.worker')
logging.basicConfig(level=logging.INFO)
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
                rows=c.execute("SELECT tenant,id,trace_id,parent_span_id FROM outbox WHERE NOT sent ORDER BY tenant,id LIMIT 32 FOR UPDATE SKIP LOCKED").fetchall()
                for t,i,trace_id,parent_span_id in rows:
                    ch.basic_publish("", "orders",json.dumps([t,i]),pika.BasicProperties(delivery_mode=2,correlation_id=trace_id,headers={'parent_span_id':parent_span_id} if parent_span_id else {}),mandatory=True)
                    c.execute("UPDATE outbox SET sent=true WHERE tenant=%s AND id=%s",(t,i))
            method,properties,body=ch.basic_get("orders",auto_ack=False)
            if method:
                try:
                    t,i=json.loads(body)
                    with span('projection.commit',properties.correlation_id,(properties.headers or {}).get('parent_span_id')) if valid_trace(properties.correlation_id) else nullcontext():
                        with db() as c:
                            c.execute("INSERT INTO processed SELECT tenant,id,amount FROM orders WHERE tenant=%s AND id=%s ON CONFLICT DO NOTHING",(t,i))
                    ch.basic_ack(method.delivery_tag)
                    if valid_trace(properties.correlation_id):
                        logger.info('request_id=%s stage=projection_committed',properties.correlation_id)
                except (ValueError,TypeError):
                    ch.basic_reject(method.delivery_tag,requeue=False)
            else:
                connection.sleep(.2)
    finally:
        connection.close()
if __name__=="__main__":
    run()
