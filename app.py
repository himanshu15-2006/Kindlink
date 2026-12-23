from flask import Flask, render_template, jsonify, request
from recommender import recommend

app = Flask(__name__)

# Expanded Verified NGOs
NGO_DATA = [
    {"id": 1, "name": "Smile Foundation", "location": "Shivajinagar, Pune", "phone": "+91 98230 11223", "email": "help@smilefoundation.org", "upi": "DEMO - do not pay", "bank": "DEMO - not a real account", "lat": 18.5308, "lng": 73.8475},
    {"id": 2, "name": "Goonj NGO", "location": "FC Road, Pune", "phone": "+91 98230 22334", "email": "contact@goonj.org", "upi": "DEMO - do not pay", "bank": "DEMO - not a real account", "lat": 18.5204, "lng": 73.8416},
    {"id": 3, "name": "Akshaya Patra Foundation", "location": "Kothrud, Pune", "phone": "+91 98230 33445", "email": "info@akshayapatra.org", "upi": "DEMO - do not pay", "bank": "DEMO - not a real account", "lat": 18.5074, "lng": 73.8077},
    {"id": 4, "name": "CRY - Child Rights and You", "location": "Aundh, Pune", "phone": "+91 98230 44556", "email": "support@cry.org", "upi": "DEMO - do not pay", "bank": "DEMO - not a real account", "lat": 18.5602, "lng": 73.8031},
    {"id": 5, "name": "SOFOSH (Society of Friends)", "location": "Camp, Pune", "phone": "+91 98230 55667", "email": "admin@sofosh.org", "upi": "DEMO - do not pay", "bank": "DEMO - not a real account", "lat": 18.5167, "lng": 73.8796},
    {"id": 6, "name": "Deepastambha Charitable Trust", "location": "Sadashiv Peth, Pune", "phone": "+91 98230 66778", "email": "contact@deepastambha.org", "upi": "DEMO - do not pay", "bank": "DEMO - not a real account", "lat": 18.5112, "lng": 73.8490},
    {"id": 7, "name": "Swadhar IDC", "location": "Karve Nagar, Pune", "phone": "+91 98230 77889", "email": "info@swadhar.org", "upi": "DEMO - do not pay", "bank": "DEMO - not a real account", "lat": 18.4890, "lng": 73.8160},
    {"id": 8, "name": "AASRA Foundation", "location": "Viman Nagar, Pune", "phone": "+91 98230 88990", "email": "help@aasra.org", "upi": "DEMO - do not pay", "bank": "DEMO - not a real account", "lat": 18.5679, "lng": 73.9143},
    {"id": 9, "name": "Seva Sahayog Foundation", "location": "Warje, Pune", "phone": "+91 98230 99001", "email": "connect@sevasahayog.org", "upi": "DEMO - do not pay", "bank": "DEMO - not a real account", "lat": 18.4812, "lng": 73.7932},
    {"id": 10, "name": "Sanjeevani Life Beyond Cancer", "location": "Hadapsar, Pune", "phone": "+91 98231 00112", "email": "info@sanjeevani.org", "upi": "DEMO - do not pay", "bank": "DEMO - not a real account", "lat": 18.5089, "lng": 73.9260},
    {"id": 11, "name": "Hope For The Children Foundation", "location": "Kalyani Nagar, Pune", "phone": "+91 98231 11223", "email": "hope@hfcf.org", "upi": "DEMO - do not pay", "bank": "DEMO - not a real account", "lat": 18.5463, "lng": 73.9033},
    {"id": 12, "name": "AHAAR Food Relief", "location": "Pimple Saudagar, Pune", "phone": "+91 98231 22334", "email": "relief@ahaar.org", "upi": "DEMO - do not pay", "bank": "DEMO - not a real account", "lat": 18.5987, "lng": 73.7978},
    {"id": 13, "name": "RESQ Charitable Trust", "location": "Bavdhan, Pune", "phone": "+91 98231 33445", "email": "info@resqct.org", "upi": "DEMO - do not pay", "bank": "DEMO - not a real account", "lat": 18.5133, "lng": 73.7711},
    {"id": 14, "name": "Tara Mobile Creches", "location": "Baner, Pune", "phone": "+91 98231 44556", "email": "contact@tmcpune.org", "upi": "DEMO - do not pay", "bank": "DEMO - not a real account", "lat": 18.5590, "lng": 73.7868},
    {"id": 15, "name": "Mahesh Foundation", "location": "Wakad, Pune", "phone": "+91 98231 55667", "email": "support@maheshfoundation.org", "upi": "DEMO - do not pay", "bank": "DEMO - not a real account", "lat": 18.5982, "lng": 73.7642}
]

# Media-Specific Stories Feed (Videos & Photos matching descriptions)
STORIES_DATA = [
    {
        "id": 1,
        "type": "video",
        "category": "Child Education & Meals",
        "user": "Siddharth Mehta",
        "verified": True,
        "location": "Swargate, Pune",
        "urgency": "High Urgency",
        "urgency_class": "urgency-high",
        "media_url": "https://www.w3schools.com/html/mov_bbb.mp4",
        "caption": "👧📚 Children Education Drive: Distributing 150 school kit bags, books, and fresh lunch meals to underprivileged kids."
    },
    {
        "id": 2,
        "type": "video",
        "category": "Blood Donation Camp",
        "user": "Rohan Deshmukh",
        "verified": True,
        "location": "Kothrud, Pune",
        "urgency": "High Urgency",
        "urgency_class": "urgency-high",
        "media_url": "https://www.w3schools.com/html/movie.mp4",
        "caption": "🩸 Emergency Blood Donation Camp: Over 80 donors joined today. Urgently collecting O-ve & B+ve blood units for local hospitals."
    },
    {
        "id": 3,
        "type": "image",
        "category": "Tree Plantation Drive",
        "user": "Priya Sharma",
        "verified": True,
        "location": "Vetal Tekdi, Pune",
        "urgency": "Medium Urgency",
        "urgency_class": "urgency-low",
        "media_url": "https://images.unsplash.com/photo-1542601906990-b4d3fb778b09?q=80&w=800",
        "caption": "🌱 Green Earth Plantation: Planted 200+ native tree saplings along Vetal Tekdi trails. Seeking volunteers for Sunday watering."
    },
    {
        "id": 4,
        "type": "image",
        "category": "Food Distribution & Hunger Relief",
        "user": "Ananya Joshi",
        "verified": True,
        "location": "Aundh Shelter Home, Pune",
        "urgency": "Low Urgency",
        "urgency_class": "urgency-low",
        "media_url": "https://images.unsplash.com/photo-1488521787991-ed7bbaae773c?q=80&w=800",
        "caption": "🍲 Hunger Relief Program: Serving cooked warm evening meals to over 120 shelter home residents."
    }
]

LEADERBOARD_DATA = [
    {"rank": 1, "name": "Samarth Vaidya", "badge": "🥇 Gold Social Champion", "points": 450, "donations": "₹12,500", "hours": 32},
    {"rank": 2, "name": "Priya Sharma", "badge": "🥈 Silver Contributor", "points": 320, "donations": "₹8,000", "hours": 24},
    {"rank": 3, "name": "Amit Patel", "badge": "🥉 Bronze Volunteer", "points": 210, "donations": "₹4,500", "hours": 18},
    {"rank": 4, "name": "Rohan Kulkarni", "badge": "🌟 Active Helper", "points": 150, "donations": "₹2,000", "hours": 12},
    {"rank": 5, "name": "Neha Verma", "badge": "🌱 Impact Starter", "points": 95, "donations": "₹1,000", "hours": 8}
]

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/ngos')
def get_ngos():
    return jsonify(NGO_DATA)

@app.route('/api/recommend')
def get_recommendations():
    return jsonify(recommend(request.args.get('q', '')[:200], NGO_DATA))

@app.route('/api/stories', methods=['GET', 'POST'])
def get_stories():
    if request.method == 'POST':
        data = request.json
        media_type = "video" if data.get("media_url", "").endswith(('.mp4', '.mov', '.webm')) or "video" in data.get("media_type", "").lower() else "image"
        
        new_story = {
            "id": len(STORIES_DATA) + 1,
            "type": media_type,
            "category": data.get("category", "Community Drive"),
            "user": data.get("user", "Samarth Vaidya"),
            "verified": True,
            "location": data.get("location", "Pune"),
            "urgency": data.get("urgency", "Medium Urgency"),
            "urgency_class": "urgency-high" if "High" in data.get("urgency", "") else "urgency-low",
            "media_url": data.get("media_url", "https://images.unsplash.com/photo-1542601906990-b4d3fb778b09?q=80&w=800"),
            "caption": data.get("caption", "Community social drive update.")
        }
        STORIES_DATA.insert(0, new_story)
        return jsonify({"success": True, "story": new_story})
    return jsonify(STORIES_DATA)

@app.route('/api/leaderboard')
def get_leaderboard():
    return jsonify(LEADERBOARD_DATA)

if __name__ == '__main__':
    app.run(debug=True)