import pymysql
import time
import random
import string

import DB_CONFIG from config

AB_CONFIG = {
	'IP': '130.88.226.16',
	'UID': 1,
}

def generate_invite_code(length=8):
	return ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))

def insert_invite_code(_, uid=AB_CONFIG['UID'], ip=AB_CONFIG['IP']):
	invite_code = generate_invite_code()
	addtime = int(time.time())
	endtime = addtime + 60 * 15

	conn = pymysql.connect(**DB_CONFIG)
	try:
		with conn.cursor() as cursor:
			sql = """
			INSERT INTO pre_common_invite (uid, code, inviteip, dateline, endtime, status)
			VALUES (%s, %s, %s, %s, %s, 1)
			"""
			cursor.execute(sql, (uid, invite_code, ip, addtime, endtime))
		conn.commit()
	finally:
		conn.close()

	return invite_code
	
if __name__ == "__main__":
	print(insert_invite_code())
