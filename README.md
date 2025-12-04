# Google Places Crawler

A multi-threaded Python crawler that systematically collects place data from Google Places API across any geographic region. Configure it to search for any place type (restaurants, gas stations, hotels, etc.) and customize the search area.

## Features

- 🌎 **Flexible Geographic Coverage**: Configurable bounding box for any region (default: USA)
- 🔍 **Intelligent Search**: Uses multiple search strategies (nearby search + text search)
- 📊 **Dense Area Detection**: Automatically detects and handles high-density areas with sub-grid splitting
- 🚀 **Multi-threaded**: Configurable worker threads for parallel processing
- 💾 **Progress Tracking**: Saves progress to SQLite, allowing resume after interruption
- 🔄 **Automatic Retry**: Handles rate limits and server errors with exponential backoff
- 🗄️ **SQLite Database**: Stores all place data with deduplication
- ⚙️ **Highly Configurable**: Easy to customize place types, keywords, and search parameters

## Prerequisites

- Python 3.7+
- Google Places API key with the following APIs enabled:
  - Places API (New)
  - Places API

## Installation

1. Clone or download this repository

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Create a `.env` file in the project root:
```bash
GOOGLE_API_KEY=your_actual_google_api_key_here
```

Replace `your_actual_google_api_key_here` with your actual Google API key.

## Configuration

Edit `config.py` to customize the crawler:

### Place Types
```python
PLACE_TYPES = ["restaurant"]  # Or ["gas_station", "hotel", "car_wash", etc.]
```
See [Google Places API place types](https://developers.google.com/maps/documentation/places/web-service/place-types) for available types.

### Search Keywords
```python
PRIMARY_KEYWORD = "restaurant"
TEXT_SEARCH_KEYWORDS = ["restaurant", "dining", "cafe", "bistro"]
```

### Geographic Region
```python
USA_BOUNDING_BOX = {
    "min_lat": 24.396308,
    "max_lat": 49.384358,
    "min_lng": -124.848974,
    "max_lng": -66.885444
}
```
Modify this to target any geographic region.

### Other Settings
- **Grid Spacing**: `BASE_GRID_SPACING_KM` (default: 10 km)
- **Thread Count**: `THREAD_COUNT` (default: 20)
- **Search Radius**: `RADIUS_METERS` and `DENSE_RADIUS_METERS`
- **Database File**: `DATABASE_FILE`

## Usage

1. Configure your place types and keywords in `config.py`

2. Run the crawler:
```bash
python main.py
```

Or use it programmatically:
```python
from database import init_db
from crawler import run_crawler

if __name__ == "__main__":
    init_db()
    run_crawler()
```

## How It Works

1. **Grid Generation**: Creates a base grid of points across the configured region (default: 10 km spacing)
2. **Search Execution**: For each grid point:
   - Performs nearby search for places matching `PLACE_TYPES`
   - If dense area detected (40+ results), splits into 3x3 sub-grid for better coverage
   - Performs text searches with keywords from `TEXT_SEARCH_KEYWORDS`
   - Deduplicates results by place_id
3. **Details Fetching**: Fetches full place details for each unique place
4. **Data Storage**: Saves all data to SQLite database
5. **Progress Tracking**: Saves current grid index, allowing resume after interruption

## Database Schema

### `places` table
- `place_id` (PRIMARY KEY)
- `name`
- `address`
- `lat`, `lng`
- `rating`, `rating_count`
- `types`
- `phone`
- `website`
- `business_status`
- `json_raw` (full JSON response)
- `last_updated`

### `progress` table
- `key` (PRIMARY KEY)
- `value` (current grid index)

## Rate Limiting

The crawler automatically limits requests to 10 requests/second to comply with Google API limits. It includes:
- Automatic throttling
- Retry logic for 429 errors
- Exponential backoff for server errors

## Logging

Logs are written to:
- Console (stdout)
- File: `crawler.log`

## Resuming

If the crawler is interrupted, it will automatically resume from the last saved grid index when restarted.

## Example Use Cases

- **Restaurants**: Search for all restaurants in a region
- **Gas Stations**: Map all fuel stations
- **Hotels**: Collect hotel data for market analysis
- **Car Washes**: Find all car wash businesses
- **Any Place Type**: Configure for any Google Places API supported type

## Notes

- The crawler processes thousands of grid points, so a full region crawl may take several hours or days
- Ensure your Google API key has sufficient quota
- The database file will grow as data is collected
- Dense areas (cities) will take longer due to sub-grid splitting
- Adjust `BASE_GRID_SPACING_KM` based on your needs (smaller = more thorough but slower)

## License

This project is provided as-is for educational and research purposes.
