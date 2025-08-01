# Contributing to Israeli Flight API

Thank you for your interest in contributing to the Israeli Flight API! This document provides guidelines and instructions for contributing to the project.

## Table of Contents

- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Making Changes](#making-changes)
- [Submitting Changes](#submitting-changes)
- [Code Style](#code-style)
- [Testing](#testing)
- [Issue Reporting](#issue-reporting)

## Getting Started

1. Fork the repository on GitHub
2. Clone your fork locally:
   ```bash
   git clone https://github.com/your-username/israeli-flight-api.git
   cd israeli-flight-api
   ```
3. Create a new branch for your feature or bug fix:
   ```bash
   git checkout -b feature/your-feature-name
   ```

## Development Setup

### Using Docker (Recommended)

```bash
# Start the development environment
docker-compose up -d

# View logs
docker-compose logs -f
```

### Manual Setup

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables
export DEBUG=true
export LOG_LEVEL=DEBUG
export USE_MOCK_DATA=true

# Run the application
python app.py
```

## Making Changes

### Code Organization

- `app.py` - Main Flask application
- `models/` - Data models and schemas
- `services/` - Business logic and external integrations
- `config.py` - Configuration management

### Adding New Features

1. **Create the feature branch**:
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Implement your changes**:
   - Add new functionality in appropriate modules
   - Update configuration if needed
   - Add error handling

3. **Test your changes**:
   ```bash
   # Test with mock data
   curl "http://localhost:3000/flights/arrivals?mock=true"
   
   # Test specific endpoints
   curl "http://localhost:3000/your-new-endpoint"
   ```

### Bug Fixes

1. **Create a bug fix branch**:
   ```bash
   git checkout -b fix/bug-description
   ```

2. **Identify and fix the issue**:
   - Add logging to help debug
   - Handle edge cases
   - Test the fix thoroughly

3. **Verify the fix**:
   - Test the specific scenario that caused the bug
   - Run general functionality tests

## Submitting Changes

1. **Commit your changes**:
   ```bash
   git add .
   git commit -m "Add: Brief description of your changes"
   ```

2. **Push to your fork**:
   ```bash
   git push origin feature/your-feature-name
   ```

3. **Create a Pull Request**:
   - Go to the original repository on GitHub
   - Click "New Pull Request"
   - Provide a clear title and description
   - Reference any related issues

### Pull Request Guidelines

- **Title**: Use a clear, descriptive title
- **Description**: Explain what changes you made and why
- **Testing**: Describe how you tested your changes
- **Screenshots**: Include screenshots for UI changes (if applicable)

## Code Style

### Python Style Guidelines

- Follow PEP 8 style guidelines
- Use meaningful variable and function names
- Add docstrings for classes and functions
- Keep functions small and focused

### Example:

```python
def get_flight_data(flight_number: str) -> Optional[Flight]:
    """
    Retrieve flight information by flight number.
    
    Args:
        flight_number: The flight number to search for
        
    Returns:
        Flight object if found, None otherwise
    """
    try:
        # Implementation here
        pass
    except Exception as e:
        logger.error(f"Error retrieving flight {flight_number}: {e}")
        return None
```

### Configuration

- Use environment variables for configuration
- Add new config options to `config.py`
- Document configuration options in README

## Testing

### Manual Testing

```bash
# Health check
curl http://localhost:3000/health

# Test arrivals
curl "http://localhost:3000/flights/arrivals?mock=true"

# Test departures
curl "http://localhost:3000/flights/departures?mock=true"

# Test specific flight
curl "http://localhost:3000/flights/LY300"

# Test error handling
curl "http://localhost:3000/flights/INVALID"
```

### Testing Checklist

- [ ] API endpoints return correct HTTP status codes
- [ ] Error handling works properly
- [ ] Caching functions correctly
- [ ] Docker containers start successfully
- [ ] Environment configuration works
- [ ] Mock data functions properly

## Issue Reporting

### Bug Reports

When reporting bugs, please include:

- **Description**: Clear description of the issue
- **Steps to Reproduce**: Detailed steps to reproduce the bug
- **Expected Behavior**: What you expected to happen
- **Actual Behavior**: What actually happened
- **Environment**: OS, Docker version, etc.
- **Logs**: Relevant error messages or logs

### Feature Requests

When requesting features, please include:

- **Description**: Clear description of the feature
- **Use Case**: Why this feature would be useful
- **Implementation Ideas**: Any thoughts on how to implement it

## Development Tips

### Debugging

- Use `DEBUG=true` environment variable for detailed logging
- Check Docker logs: `docker-compose logs -f api`
- Use mock data for testing: `?mock=true` parameter

### Common Issues

1. **Port conflicts**: Change port in docker-compose.yml
2. **Redis connection**: Check if Redis container is running
3. **External API limits**: Use mock data for development

## Questions?

If you have questions about contributing, please:

1. Check existing issues and discussions
2. Create a new issue with the "question" label
3. Reach out to the maintainers

Thank you for contributing to the Israeli Flight API!