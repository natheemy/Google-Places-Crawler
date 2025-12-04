# crawler.py

import threading
from queue import Queue
from grid import generate_base_grid
from detectors import is_dense_area
from splitter import generate_dense_grid, generate_offset_points
from api_client import nearby_search, text_search, fetch_place_details
from dedupe import merge_unique_places
from database import upsert_place, save_progress, load_progress
from logger import LOGGER
from config import (
    PRIMARY_KEYWORD,
    TEXT_SEARCH_KEYWORDS,
    RADIUS_METERS,
    DENSE_RADIUS_METERS,
    THREAD_COUNT
)

RESULT_QUEUE = Queue()
DETAILS_QUEUE = Queue()


def worker_search():
    while True:
        job = RESULT_QUEUE.get()
        if job is None:
            break

        index, lat, lng = job

        LOGGER.info(f"[GRID #{index}] Searching at {lat},{lng}")

        base_results = nearby_search(lat, lng, RADIUS_METERS, PRIMARY_KEYWORD)
        final_places = base_results.copy()

        if is_dense_area(base_results):
            LOGGER.info(f"[GRID #{index}] Dense area detected")

            for d_lat, d_lng in generate_dense_grid(lat, lng):
                final_places.extend(nearby_search(d_lat, d_lng, DENSE_RADIUS_METERS, PRIMARY_KEYWORD))

            for o_lat, o_lng in generate_offset_points(lat, lng):
                final_places.extend(nearby_search(o_lat, o_lng, DENSE_RADIUS_METERS, PRIMARY_KEYWORD))

        for keyword in TEXT_SEARCH_KEYWORDS:
            final_places.extend(text_search(keyword, lat, lng, RADIUS_METERS))

        unique_list = merge_unique_places(final_places)

        for p in unique_list:
            pid = p.get("id")
            if pid:
                DETAILS_QUEUE.put(pid)

        # Save progress
        save_progress(index)

        RESULT_QUEUE.task_done()



def worker_details():
    while True:
        pid = DETAILS_QUEUE.get()
        if pid is None:
            break

        details = fetch_place_details(pid)
        if details:
            upsert_place(details)

        DETAILS_QUEUE.task_done()



def run_crawler():
    LOGGER.info("Loading base grid...")
    base_points = generate_base_grid()
    LOGGER.info(f"Total grid points: {len(base_points)}")

    start_index = load_progress()
    LOGGER.info(f"Resuming from grid #{start_index}")

    # Start threads
    for _ in range(THREAD_COUNT):
        threading.Thread(target=worker_search, daemon=True).start()

    for _ in range(THREAD_COUNT):
        threading.Thread(target=worker_details, daemon=True).start()

    # Queue jobs starting from resume point
    for i in range(start_index, len(base_points)):
        lat, lng = base_points[i]
        RESULT_QUEUE.put((i, lat, lng))

    RESULT_QUEUE.join()
    DETAILS_QUEUE.join()

    LOGGER.info("Crawling completed successfully.")
