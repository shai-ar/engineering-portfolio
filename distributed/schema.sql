CREATE TABLE orders(tenant text,id text,amount bigint NOT NULL CHECK(amount>0),PRIMARY KEY(tenant,id));
CREATE TABLE outbox(tenant text,id text,trace_id text, parent_span_id text, sent boolean NOT NULL DEFAULT false,PRIMARY KEY(tenant,id),FOREIGN KEY(tenant,id) REFERENCES orders);
CREATE TABLE processed(tenant text,id text,amount bigint NOT NULL,PRIMARY KEY(tenant,id),FOREIGN KEY(tenant,id) REFERENCES orders);
