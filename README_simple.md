# Israeli Flight API - Simple Version

A lightweight Flask REST API that provides flight information for Israeli airports, specifically Ben Gurion International Airport.

## 🚀 Features

- **Flight Data**: Get arrivals and departures from Ben Gurion Airport
- **Simple Caching**: In-memory caching for better performance
- **Easy Setup**: Just one main file with minimal dependencies
- **Mock Data**: Realistic flight data for testing and demonstration
- **RESTful API**: Clean and simple API endpoints
- **Health Monitoring**: Built-in health check endpoint

## 📋 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | API information |
| `GET` | `/health` | Health check |
| `GET` | `/flights/arrivals` | Get arriving flights |
| `GET` | `/flights/departures` | Get departing flights |
| `GET` | `/flights/{flight_number}` | Get specific flight info |
| `POST` | `/cache/clear` | Clear cache |

## 🔧 Quick Start

### Method 1: Python (Recommended)

```bash
# Install dependencies
pip install -r simple_requirements.txt

# Run the application
python simple_app.py
```

The API will be available at: **http://localhost:5000**

### Method 2: Docker

```bash
# Build Docker image
docker build -f simple_Dockerfile -t flight-api .

# Run container
docker run -p 5000:5000 flight-api
```

## 📊 Example Usage

### Test the API
```bash
# Check if API is running
curl http://localhost:5000/health

# Get flight arrivals
curl http://localhost:5000/flights/arrivals

# Get flight departures  
curl http://localhost:5000/flights/departures

# Get specific flight
curl http://localhost:5000/flights/LY300

# Clear cache
curl -X POST http://localhost:5000/cache/clear
```

### Example Response
```json
{
  "flights": [
    {
      "flight_number": "LY300",
      "airline": "EL AL",
      "flight_type": "arrival",
      "scheduled_time": "2025-01-31 14:30",
      "status": "scheduled",
      "origin": "New York",
      "destination": "Tel Aviv",
      "terminal": "Terminal 3",
      "gate": "Gate 10"
    }
  ],
  "total_count": 15,
  "last_updated": "2025-01-31 12:00:00",
  "data_source": "mock_data"
}
```

## ⚙️ Configuration

Set environment variables to customize the API:

```bash
# Set custom port
export PORT=8080

# Enable/disable debug mode
export DEBUG=true

# Run with custom settings
python simple_app.py
```

## 📁 Project Structure

```
├── simple_app.py           # Main application (single file)
├── simple_requirements.txt # Python dependencies
├── simple_Dockerfile       # Docker container setup
└── README_simple.md        # This documentation
```

## 🔍 How It Works

1. **Flask Server**: Lightweight web server handling HTTP requests
2. **Mock Data**: Generates realistic flight data for demonstration
3. **In-Memory Cache**: Stores responses for 5 minutes to improve performance
4. **Error Handling**: Proper HTTP status codes and error messages
5. **Logging**: Basic logging for monitoring and debugging

## 🎯 Key Features

- **Single File**: Everything in one `simple_app.py` file
- **No Database**: Uses in-memory storage for simplicity
- **Mock Data**: Realistic flight information without external dependencies
- **Caching**: Simple 5-minute cache to avoid repeated processing
- **Cross-Origin**: CORS enabled for web browser access

## 🚧 Development

### Running in Development Mode
```bash
export DEBUG=true
python simple_app.py
```

### Testing Different Scenarios
```bash
# Test multiple requests (should use cache on second request)
curl http://localhost:5000/flights/arrivals
curl http://localhost:5000/flights/arrivals

# Clear cache and test again
curl -X POST http://localhost:5000/cache/clear
curl http://localhost:5000/flights/arrivals
```

## 📞 API Response Format

All responses follow this structure:

**Success Response:**
```json
{
  "flights": [...],
  "total_count": 15,
  "last_updated": "2025-01-31 12:00:00",
  "data_source": "mock_data"
}
```

**Error Response:**
```json
{
  "error": "Error description",
  "message": "Detailed error message"
}
```

## 🤝 Contributing

This is a simplified educational version. To contribute:

1. Fork the repository
2. Make your changes to `simple_app.py`
3. Test your changes
4. Submit a pull request

## 📄 License

MIT License - feel free to use this project for learning and development.

---

**Note**: This is a simplified version designed for easy understanding and quick setup. It uses mock data for demonstration purposes.