# app.py - FINAL WORKING VERSION

from flask import Flask, render_template, request, jsonify
from scraper import DelhiCourtsScraper
from datetime import datetime

app = Flask(__name__)

@app.route('/')
def index():
    today_date = datetime.now().strftime('%Y-%m-%d')
    return render_template('index.html', default_date=today_date)

@app.route('/fetch_causelists', methods=['POST'])
def fetch_causelists():
    data = request.get_json()
    date_str = data.get('date', '').strip()

    if not date_str:
        return jsonify({'status': 'error', 'message': 'Date is a required field.'}), 400

    try:
        print(f"\n--- Starting Scrape for New Delhi Cause Lists on {date_str} ---")
        scraper = DelhiCourtsScraper()
        results = scraper.fetch_all_cause_lists(date_str)
        print("--- Scrape Request Finished ---")
        return jsonify(results)
    except Exception as e:
        print(f"ERROR: {e}")
        return jsonify({'status': 'error', 'message': f'A server error occurred: {str(e)}'}), 500

if __name__ == '__main__':
    print("=" * 60)
    print("⚖️  New Delhi Courts Cause List Scraper (Final Version)")
    print("=" * 60)
    # Use debug=False to prevent server restarts
    app.run(debug=False, host='0.0.0.0', port=5000)