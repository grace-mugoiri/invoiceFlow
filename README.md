![Live](https://img.shields.io/website?down_message=offline&up_message=live&url=https%3A%2F%2Ftaprooting.onrender.com)

# tapRooting

A small Flask web app for exploring Bitcoin address types and simple wallet quizzes. It demonstrates address generation/derivation (including Taproot) and provides interactive quizzes that explain wallet trade-offs.

## Live demo
- https://taprooting.onrender.com/

## Features
- Guess an address type (legacy, nested SegWit, native SegWit, Taproot)
- Wallet recommendation quiz (hot vs cold vs custodial vs multisig)
- Small, educational UI in the `*.html` templates

## Requirements
- Python 3.8+
- See `requirements.txt` for Python dependencies

## Quickstart
1. Install dependencies:

```bash
python -m pip install -r requirements.txt
```

2. Run the app:

```bash
python app.py
```

3. Open the app in your browser at: http://127.0.0.1:5050

## Files of interest
- `app.py` — Flask application and routes
- `btc_tools.py` — Bitcoin utility functions used by the app
- `*.html` templates — UI for the games and pages

## Author
Grace Mugoiri — https://github.com/grace-mugoiri

## License
This project is available under the MIT License — see the [LICENSE](LICENSE) file for details.
