from flask import Flask, request, jsonify
import config
from alpaca_client import alpaca

app = Flask(__name__)

@app.route('/webhook', methods=['POST'])
def webhook():
    data = request.json
    if data.get('secret') != config.WEBHOOK_SECRET:
        return jsonify({'error': 'Unauthorized'}), 403

    # Parse TradingView alert message3
    symbol = data.get('symbol')
    side = data.get('side')  # 'buy' or 'sell'
    qty = float(data.get('qty', 1))  # Default to 1 if not specified

    if not symbol or side not in ['buy', 'sell']:
        return jsonify({'error': 'Invalid data'}), 400

    try:
        order = alpaca.submit_market_order(symbol, qty, side)
        print("Order placed!")
        return jsonify({'status': 'order placed', 'order_id': order.id}), 200
    except Exception as e:
        print("Alpaca error:", str(e)) 
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(port=5000)