import json
import urllib.request
import urllib.parse

TELEGRAM_TOKEN = ""
SERPAPI_KEY = ""

def lambda_handler(event, context):
    body = json.loads(event.get("body", "{}"))

    chat_id = body.get("message", {}).get("chat", {}).get("id")
    user_text = body.get("message", {}).get("text", "").strip()

    if not chat_id or not user_text:
        return {"statusCode": 200, "body": "no message"}

    query = urllib.parse.quote(user_text)

    serpapi_url = (
        "https://serpapi.com/search.json?"
        f"q={query}&"
        "tbm=shop&"
        "device=mobile&"
        "gl=ua&"
        "hl=uk&"
        "google_domain=google.com.ua&"
        f"api_key={SERPAPI_KEY}"
    )

    product = fetch_first_product(serpapi_url)

    if not product:
        send_telegram(chat_id, f"No products found for *{user_text}*")
    else:
        immersive_url = product.get("serpapi_immersive_product_api")
        message = format_immersive_stores(immersive_url)  
        send_telegram(chat_id, message)

    return {"statusCode": 200, "body": "ok"}

def fetch_first_product(url):
    try:
        with urllib.request.urlopen(url, timeout=10) as response:
            data = json.loads(response.read())
            results = data.get("shopping_results", [])
            return results[0] if results else None
    except Exception as e:
        print("SerpAPI error:", e)
        return None

    title = p.get("title", "Unknown product")
    price = p.get("price", "N/A")
    rating = p.get("rating", "N/A")
    reviews = p.get("reviews", "0")
    buy_link = p.get("product_link")

    immersive_api = p.get("serpapi_immersive_product_api", "")
    text = (
        f"*{title}*\n"
        f"Price: {price}\n"
        f"Rating: {rating} ({reviews} reviews)\n"
    )
    if buy_link:
        text += f"[Buy]({buy_link})\n"

    text += f"[Immersive API]({immersive_api})"

    return text
    
def fetch_immersive_data(api_url):
    if not api_url:
        return None

    api_url += f"&api_key={SERPAPI_KEY}" if "api_key=" not in api_url else ""
    try:
        with urllib.request.urlopen(api_url, timeout=10) as response:
            return json.loads(response.read())
    except Exception as e:
        print("Immersive API error:", e)
        return None

def format_immersive_stores(immersive_url=None):
    data = fetch_immersive_data(immersive_url)

    lines = []

    if not data:
        return "*🛒 Stores unavailable*"

    product = data.get("product_results", {})

    lines.append("*🧾 Product info*")

    if product.get("title"):
        lines.append(f"*Name:* {product['title']}")
    if product.get("brand"):
        lines.append(f"*Brand:* {product['brand']}")
    if product.get("rating"):
        reviews = product.get("reviews")
        reviews_text = f" ({reviews} reviews)" if reviews else ""
        lines.append(f"*Rating:* ⭐ {product['rating']}{reviews_text}")
    if product.get("price_range"):
        lines.append(f"*Price range:* {product['price_range']}")

    stores = product.get("stores", [])
    if not stores:
        lines.append("\n*🛒 No store offers found*")
        return "\n".join(lines)

    lines.append("\n*🛒 Available in stores:*")

    for store in stores[:5]:
        name = store.get("name", "Store")
        title = store.get("title")
        price = store.get("price", "N/A")
        link = store.get("link")
        rating = store.get("rating")
        reviews = store.get("reviews")
        tag = store.get("tag")

        lines.append("\n━━━━━━━━━━━━")
        lines.append(f"*🏪 {name}*")

        if tag:
            lines.append(f"_🏷️ {tag}_")

        if title:
            lines.append(f"📦 {title}")

        if rating:
            reviews_text = f" ({reviews} reviews)" if reviews else ""
            lines.append(f"⭐ {rating}{reviews_text}")

        lines.append(f"💰 *{price}*")

        if link:
            lines.append(f"🔗 [Buy]({link})")

    return "\n".join(lines)

def send_telegram(chat_id, message):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    data = urllib.parse.urlencode({
        "chat_id": chat_id,
        "text": message,
        "parse_mode": "Markdown"
    }).encode("utf-8")

    try:
        urllib.request.urlopen(url, data, timeout=5)
    except Exception as e:
        print("Telegram error:", e)