import asyncpg
import asyncio
import time

counter = {"count": 0, "total": 0, "time":0}
async def worker(db, task_id):
	"""Single worker coroutine to execute database operations."""
	async with db.acquire() as conn:
		while True:
			r1 = await conn.fetchval("SELECT token FROM public.visit ORDER BY RANDOM() LIMIT 1")
			await conn.fetchval("SELECT COUNT(count) FROM public.visit WHERE token = $1", r1)
			counter["count"] += 2

async def monitor(start_time, counter):
	"""Monitor coroutine to calculate and print operations per second."""
	while True:
		await asyncio.sleep(1)  # Monitor interval
		elapsed = time.time() - start_time
		ops = counter["count"] / elapsed
		print(f"OPI: {ops:.4f} op/sec")
		counter["total"] += counter["count"]
		counter["time"] += elapsed
		counter["count"] = 0
		start_time = time.time()

async def main(concurrency):
	"""Main entry point for initializing workers and monitoring."""
	db = await asyncpg.create_pool(
		host="default-ms7817.lan",
		user="postgres",
		password="Default",
		database="metrics1",
		max_size=64
	)
	print("Startup!")

	  # Shared counter for operation count
	start_time = time.time()

	# Create worker tasks
	workers = [asyncio.create_task(worker(db, i)) for i in range(concurrency)]

	# Create monitor task
	monitor_task = asyncio.create_task(monitor(start_time, counter))

	try:
		await asyncio.gather(*workers)
	except asyncio.CancelledError:
		print("Shutting down...")
		ops = counter["total"] / counter["time"]
		print(f"avg OPI: {ops:.4f} op/sec")
	finally:
		monitor_task.cancel()
		await db.close()

if __name__ == "__main__":
	asyncio.run(main(128))
