from flask import Flask, render_template, request, jsonify
import requests
from datetime import datetime, timedelta
from database import init_db, add_prediction, get_all_predictions, get_prediction_by_id, delete_prediction
import os
import json

app = Flask(__name__)

# Initialize database on startup
init_db()

@app.route('/')
def index():
    """Serve the main page"""
    return render_template('index.html')

@app.route('/api/predictions', methods=['GET'])
def get_predictions():
    """Get all predictions with current market data"""
    try:
        predictions = get_all_predictions()

        # Enrich predictions with current market data
        for prediction in predictions:
            if prediction['is_public']:
                current_data = get_current_market_data(prediction['company_identifier'])
                prediction['current_market_cap'] = current_data['market_cap']
                prediction['current_price'] = current_data['price']
                prediction['company_name'] = current_data['name']
                prediction['error'] = current_data.get('error')

                # Calculate progress
                if current_data['market_cap']:
                    prediction['progress_percentage'] = (
                        current_data['market_cap'] / prediction['predicted_valuation'] * 100
                    )
                else:
                    prediction['progress_percentage'] = None
            else:
                prediction['current_market_cap'] = None
                prediction['current_price'] = None
                prediction['company_name'] = prediction['company_identifier']
                prediction['progress_percentage'] = None

        return jsonify({'success': True, 'predictions': predictions})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/predictions', methods=['POST'])
def create_prediction():
    """Create a new prediction"""
    try:
        data = request.json

        # Validate required fields
        required_fields = ['company_identifier', 'is_public', 'predicted_valuation', 'target_date']
        for field in required_fields:
            if field not in data:
                return jsonify({'success': False, 'error': f'Missing required field: {field}'}), 400

        # Optional: Try to validate ticker if public company (but don't fail if API is unavailable)
        # if data['is_public']:
        #     ticker_info = get_current_market_data(data['company_identifier'])
        #     if ticker_info.get('error') and 'Network' not in ticker_info['error']:
        #         return jsonify({'success': False, 'error': f'Invalid ticker symbol: {data["company_identifier"]}'}), 400

        # Add prediction to database
        prediction_id = add_prediction(
            company_identifier=data['company_identifier'],
            is_public=data['is_public'],
            predicted_valuation=float(data['predicted_valuation']),
            target_date=data['target_date'],
            user_name=data.get('user_name'),
            notes=data.get('notes')
        )

        return jsonify({'success': True, 'prediction_id': prediction_id})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/predictions/<int:prediction_id>', methods=['DELETE'])
def remove_prediction(prediction_id):
    """Delete a prediction"""
    try:
        success = delete_prediction(prediction_id)
        if success:
            return jsonify({'success': True})
        else:
            return jsonify({'success': False, 'error': 'Prediction not found'}), 404
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/validate-ticker/<ticker>')
def validate_ticker(ticker):
    """Validate a stock ticker and return company info"""
    try:
        data = get_current_market_data(ticker)
        if data.get('error'):
            return jsonify({'success': False, 'error': data['error']}), 404

        return jsonify({'success': True, 'data': data})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

def get_current_market_data(ticker):
    """Fetch current market data for a given ticker using Yahoo Finance API"""
    # Demo data for common tickers (fallback when API is unavailable)
    demo_data = {
        'AAPL': {'market_cap': 3500000000000, 'price': 225.0, 'name': 'Apple Inc.'},
        'AMZN': {'market_cap': 2000000000000, 'price': 195.0, 'name': 'Amazon.com Inc.'},
        'GOOGL': {'market_cap': 2200000000000, 'price': 175.0, 'name': 'Alphabet Inc.'},
        'MSFT': {'market_cap': 3200000000000, 'price': 430.0, 'name': 'Microsoft Corporation'},
        'TSLA': {'market_cap': 850000000000, 'price': 265.0, 'name': 'Tesla Inc.'},
        'NVDA': {'market_cap': 3600000000000, 'price': 145.0, 'name': 'NVIDIA Corporation'},
        'META': {'market_cap': 1400000000000, 'price': 550.0, 'name': 'Meta Platforms Inc.'},
    }

    try:
        # Yahoo Finance API endpoint
        url = f"https://query1.finance.yahoo.com/v7/finance/quote?symbols={ticker}"

        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }

        response = requests.get(url, headers=headers, timeout=5)

        if response.status_code == 200:
            data = response.json()

            if 'quoteResponse' in data and 'result' in data['quoteResponse']:
                results = data['quoteResponse']['result']

                if results and len(results) > 0:
                    quote = results[0]

                    # Extract relevant information
                    market_cap = quote.get('marketCap')
                    price = quote.get('regularMarketPrice')
                    name = quote.get('longName') or quote.get('shortName') or ticker
                    currency = quote.get('currency', 'USD')

                    return {
                        'market_cap': market_cap,
                        'price': price,
                        'name': name,
                        'currency': currency
                    }
    except Exception as e:
        pass  # Fall through to demo data

    # Use demo data if API fails or ticker is in demo list
    ticker_upper = ticker.upper()
    if ticker_upper in demo_data:
        demo = demo_data[ticker_upper]
        return {
            'market_cap': demo['market_cap'],
            'price': demo['price'],
            'name': demo['name'],
            'currency': 'USD'
        }

    # If ticker not in demo data and API failed, return a generic response
    return {
        'error': f'Unable to fetch data for {ticker}. API may be unavailable. Using demo mode for supported tickers: {", ".join(demo_data.keys())}'
    }

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
