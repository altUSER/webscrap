import requests as r
import json
import os
import logging
from dotenv import load_dotenv
import random
import time
import pika

'''
Get LongPull server
Returns dict:
{'key': '<session_key>', 'server': '<lp_server>', 'ts': 'timestamp'}

Docs: https://dev.vk.com/ru/method/groups.getLongPollServer
'''
def groups_getLongPollServer(group_id, token, api_server, api_vers):

    headers = {"Authorization": "Bearer " + token}

    data = {
        'group_id': group_id,
        'v': api_vers
    }

    resp = r.post(f'{api_server}method/groups.getLongPollServer', data=data, headers=headers)

    return resp.json()['response']

'''
Send LongPool query and whait timeout
lp_data from groups_getLongPollServer()
other from docs

Docs: https://dev.vk.com/ru/api/user-long-poll/getting-started
'''

def whait_lp_event(lp_data, timeout, ts, mode, version):

    data = {
        'act': 'a_check', # idk, what is it
        'key': lp_data['key'],
        'ts': ts,
        'wait': timeout,
        'mode': mode,
        'version': version
    }

    resp = r.get(f'{lp_data['server']}', params=data)

    return resp.json()

'''
Send message to chat by peer_id, owner_id and media_id.

owner_id and media_id from whait_lp_event

Docs: https://dev.vk.com/ru/method/messages.send
'''
def send_post_to_chat(token, peer_id, owner_id, media_id, random_id, api_server, api_vers):

    headers = {"Authorization": "Bearer " + token}

    data = {
        'peer_id': peer_id,
        'random_id': random_id,
        'v': api_vers,
        'attachment': f'wall{owner_id}_{media_id}'

    }

    #print(data)

    resp = r.get(f'{api_server}method/messages.send', params=data, headers=headers)

    return resp.json()



### Load ENV params

load_dotenv()

api_vers = os.getenv('API_VERS')
api_server = os.getenv('API_SERVER')

group_id = os.getenv('GROUP_ID')
token = os.getenv('TOKEN')
peer_id = os.getenv('PEER_ID', 0)
log_level = os.getenv("LOG_LEVEL", "INFO").upper()
log_mode = int(os.getenv('LOG_MODE', 0))

### MAIN

logger = logging.getLogger(__name__)

try:
    level = getattr(logging, log_level)
except AttributeError:
    level = logging.INFO

logging.basicConfig(
    level=level,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


if log_mode == 1:
    connection = pika.BlockingConnection(pika.ConnectionParameters('localhost'))
    channel = connection.channel()
    channel.queue_declare(queue='vk_messages')
    connection.close()

lp_data = None

while True:

    if not lp_data:
        #logger.info('Requesting LP data...')
        try:
            lp_data = groups_getLongPollServer(group_id, token, api_server, api_vers)
            #logger.info(f'Got LP data: {lp_data}')
            ts = lp_data['ts']
        except Exception as e:
            logger.error(e)
            time.sleep(2)
            continue

    try:
        event = whait_lp_event(lp_data=lp_data, timeout=25, ts=ts, mode=2, version=3)
        #logger.debug(f'Got event {event}')
    except Exception as e:
        logger.error(f'Cannot get event. Renewing lp_data, Exception: {e}')
        lp_data = None
        time.sleep(2)
        continue

    if not 'failed' in event and 'updates' in event and 'ts' in event:
        ts = event['ts']

        try:
            for update in event['updates']:
                if update['type'] == 'wall_post_new' and update['group_id'] == int(group_id):
                    logger.info(f'Got new post: {update['object']}')

                    random_id =  random.randint(-2**31, 2**31 - 1)
                    res = send_post_to_chat(token=token, peer_id=peer_id, owner_id=update['object']['owner_id'], media_id=update['object']['id'], random_id=random_id, api_server=api_server, api_vers=api_vers)
                    logger.debug(f'Send post to chat. Response: {res}')
                elif update['type'] == 'message_new' and log_mode == 1:
                    logger.info(f'Got new message: {update['object']}')
                    connection = pika.BlockingConnection(pika.ConnectionParameters('localhost'))
                    channel = connection.channel()

                    channel.basic_publish(exchange='', routing_key='vk_messages', body=json.dumps(update))

                    connection.close()

        except Exception as e:
            logger.error(e)
            time.sleep(2)
            continue

    elif event['failed'] == 1 and 'ts' in event:
        ts = event['ts']

    elif event['failed'] == 2:
        lp_data = None
        logger.warning('The key has expired')
        logger.debug(f'Got failed event {event}')
        continue

    else:
        logger.debug(f'Got failed event {event}')
        lp_data = None
        continue