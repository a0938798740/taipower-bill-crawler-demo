#!/usr/bin/env python
#coding=utf-8

"""
[DEMO VERSION] Multiprocessing Task Manager
Orchestrates parallel crawling tasks using RabbitMQ (Pika) and Python Multiprocessing.
"""

import json
import pika
from multiprocessing import Process
import config as conf
from tpcrawler import tpc_crawler

def worker_job():
    """
    Worker process loop:
    1. Connects to RabbitMQ
    2. Pulls a task
    3. Executes the crawler
    """
    connection = pika.BlockingConnection(pika.ConnectionParameters(host='localhost'))
    channel = connection.channel()
    channel.queue_declare(queue='crawler_tasks', durable=True)

    # Define callback function for task processing
    def callback(ch, method, properties, body):
        task = json.loads(body)
        print(f" [x] Received Task for Account: {task['account']}")
        
        try:
            # Execute the heavy crawler logic
            tpc_crawler(task['account'], task['password'], task['places'], task['start'], task['end'])
            # Acknowledge task completion
            ch.basic_ack(delivery_tag=method.delivery_tag)
        except Exception as e:
            print(f" [!] Error processing task: {e}")
            # Nack/Requeue logic would go here

    channel.basic_qos(prefetch_count=1)
    channel.basic_consume(queue='crawler_tasks', on_message_callback=callback)
    
    print(' [*] Waiting for messages. To exit press CTRL+C')
    channel.start_consuming()

if __name__ == '__main__':
    # Spawn 5 parallel worker processes to handle tasks concurrently
    NUM_WORKERS = 5
    processes = []

    for i in range(NUM_WORKERS):
        p = Process(target=worker_job)
        p.start()
        processes.append(p)
        print(f"Launched Worker Process {i+1} (PID: {p.pid})")

    # Keep main process running
    for p in processes:
        p.join()
