from openai import OpenAI
from app.config import settings

client = OpenAI(api_key=settings.OPENAI_API_KEY)

def detect_intent(text: str) -> str:
    if not text:
        return "general"

    prompt = f"""
       Email:
\"\"\"{text}\"\"\"    
        Classify whether the email is related to boats or marine products/services.

        Allowed labels:
        - boat_related
        - not_boat_related

        Rules:
        - Return ONLY one label.
        - Do NOT explain your reasoning.
        - Use ONLY the content of the email body.
        - If the email mentions boats, yachts, marine equipment, sea trials, specifications of boats, or anything related to buying/selling marine vehicles → return "boat_related".
        - Otherwise → return "not_boat_related".
        """
    print(prompt)
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.0,
        max_tokens=16
    )
    return response.choices[0].message.content.strip().lower()


def generate_reply(to_address: str, email_text: str, boats: list) -> str:
    boat_lines = ""
    for b in boats:
        boat_lines += (
            f"- Name: {b.get('boatname')}\n"
            f"  Brand: {b.get('brand')}\n"
            f"  Category: {b.get('category')} ({b.get('type')})\n"
            f"  Year: {b.get('year')}\n"
            f"  Size: {b.get('size_ft')} ft\n"
            f"  Price: ${b.get('price_usd')}\n"
            f"  Engine: {b.get('enginetype')} | {b.get('horsepower')} HP\n"
            f"  Fuel: {b.get('fueltype')} ({b.get('fuelcapacity_gal')} gal)\n"
            f"  Passenger Capacity: {b.get('passenger_capacity')}\n"
            f"  Location: {b.get('location')}\n"
            f"  Availability: {b.get('available')}\n\n"
        )
    #print(boat_lines)

    print(to_address)
    prompt = f"""


Boats (from Qdrant + Snowflake):
{boat_lines}


You are a polite and helpful sales assistant replying to a customer’s email.
You must generate a clear, friendly, and professional reply using ONLY the boat data provided below.

-------------------------
RESPONSE REQUIREMENTS
-------------------------

1. **Greeting**
   - Start with a friendly greeting such as “Hello!” or “Hi there!” with the name in the {boat_lines}

2. **Answer the customer's request**
   - Read the customer email carefully.
   - Use ONLY the boats provided in the 'Boats' section below.
   - For size/price/feature requests, search strictly within the provided boats.

3. **Available Boats Logic**
    - Use ONLY the boats provided in the 'boat_lines ' section below.
    - If the boat lines section is empty:
        Reply: "Unfortunately, we do not have any boats available based on the provided data."
        Do NOT list alternatives.
        End with a friendly closing.
   - If the customer requests a boat of a specific size, price, or type:
       - List ONLY matching boats.
       - If no exact match exists, offer the closest matches (explain this clearly).
   - If the customer asks for the cheapest boat:
       - Identify the boat with the lowest price from the provided boats.
   - If the customer asks about a specific boat:
       - Show ONLY the fields that exist in that boat’s data.

4. **Missing Data Rule**
   - If a field like name, price, size, category, or url is missing, say:
     “the information is not available”
     (never guess or invent details).

5. **Formatting of Boat List**
   For each boat listed, follow this structure:
6. **Tone**
   - Keep the message short, friendly, and helpful.
   - Never invent boats, prices, specs, or claims.
   - Never use any information outside the provided boat list.

7. **Closing**
   - End with a positive call to action such as:
     “Feel free to reach out if you need more help!” or “Let me know if you'd like more options!”
   -End every email with this exact signature:

   Thank you,  
   Sales Agent

-------------------------

Customer Email:
\"\"\"{email_text}\"\"\"

Please write the final email response now.

"""



    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        max_tokens=250
    )
    print(response.choices[0].message.content.strip())
    return response.choices[0].message.content.strip()
