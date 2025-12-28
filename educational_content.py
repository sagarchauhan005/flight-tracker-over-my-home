"""
Educational Content for Kids (Ages 3-6)
Simple, age-appropriate facts about aircraft, airlines, and aviation.
"""

from typing import Optional

# Aircraft type facts (simple and fun)
AIRCRAFT_FACTS = {
    "boeing": {
        "name": "Boeing",
        "facts": [
            "Boeing makes big airplanes that can carry lots of people!",
            "Some Boeing planes can fly for 12 hours without stopping!",
            "Boeing airplanes are used all around the world.",
        ],
        "emoji": "✈️"
    },
    "airbus": {
        "name": "Airbus",
        "facts": [
            "Airbus makes super big airplanes with two floors!",
            "Airbus planes are very quiet and comfortable.",
            "Airbus is a company from Europe that makes amazing planes!",
        ],
        "emoji": "🛫"
    },
    "cessna": {
        "name": "Cessna",
        "facts": [
            "Cessna makes smaller airplanes for learning to fly!",
            "Cessna planes are great for short trips.",
            "Many pilots learn to fly in Cessna airplanes!",
        ],
        "emoji": "🛩️"
    },
    "default": {
        "name": "Airplane",
        "facts": [
            "Airplanes are amazing machines that can fly in the sky!",
            "Airplanes help people travel to faraway places quickly!",
            "Pilots are special people who know how to fly airplanes!",
        ],
        "emoji": "✈️"
    }
}

# Airline fun facts (simple language)
AIRLINE_FACTS = {
    "air india": {
        "name": "Air India",
        "facts": [
            "Air India is India's national airline!",
            "Air India flies to many countries around the world.",
            "The Air India plane has a special red and white design!",
        ],
        "emoji": "🇮🇳"
    },
    "emirates": {
        "name": "Emirates",
        "facts": [
            "Emirates is a very big airline from Dubai!",
            "Emirates has huge airplanes that can carry 500 people!",
            "Emirates planes fly to over 150 cities!",
        ],
        "emoji": "🇦🇪"
    },
    "lufthansa": {
        "name": "Lufthansa",
        "facts": [
            "Lufthansa is Germany's biggest airline!",
            "Lufthansa planes have a blue crane bird on the tail!",
            "Lufthansa flies to many places in Europe and the world!",
        ],
        "emoji": "🇩🇪"
    },
    "default": {
        "name": "Airline",
        "facts": [
            "Airlines help people travel to different places!",
            "Airlines have many airplanes that fly every day!",
            "Airlines make sure everyone has a safe and fun trip!",
        ],
        "emoji": "✈️"
    }
}

# General aviation facts
GENERAL_FACTS = [
    "Did you know? Airplanes can fly faster than cars!",
    "Fun fact: Some airplanes can fly higher than mountains!",
    "Cool fact: Airplanes have special wings that help them stay in the sky!",
    "Amazing: Airplanes can travel around the whole world!",
    "Wow: Airplanes can carry hundreds of people at once!",
]

def get_aircraft_fact(aircraft_type: str) -> dict:
    """Get educational facts about an aircraft type."""
    if not aircraft_type:
        return AIRCRAFT_FACTS["default"]
    
    aircraft_lower = aircraft_type.lower()
    
    # Check for Boeing
    if "boeing" in aircraft_lower:
        return AIRCRAFT_FACTS["boeing"]
    # Check for Airbus
    elif "airbus" in aircraft_lower:
        return AIRCRAFT_FACTS["airbus"]
    # Check for Cessna
    elif "cessna" in aircraft_lower:
        return AIRCRAFT_FACTS["cessna"]
    else:
        return AIRCRAFT_FACTS["default"]

def get_airline_fact(airline_name: str) -> dict:
    """Get educational facts about an airline."""
    if not airline_name:
        return AIRLINE_FACTS["default"]
    
    airline_lower = airline_name.lower()
    
    # Check for specific airlines
    if "air india" in airline_lower or "airindia" in airline_lower:
        return AIRLINE_FACTS["air india"]
    elif "emirates" in airline_lower:
        return AIRLINE_FACTS["emirates"]
    elif "lufthansa" in airline_lower:
        return AIRLINE_FACTS["lufthansa"]
    else:
        return AIRLINE_FACTS["default"]

def get_speed_comparison(speed_knots: Optional[int]) -> str:
    """Get a kid-friendly speed comparison."""
    if not speed_knots:
        return "This plane is flying very fast!"
    
    speed_mph = int(speed_knots * 1.15078)  # Convert knots to mph
    
    if speed_mph < 100:
        return f"This plane is flying at {speed_mph} miles per hour - faster than a car!"
    elif speed_mph < 300:
        return f"This plane is flying at {speed_mph} miles per hour - as fast as a race car!"
    elif speed_mph < 500:
        return f"This plane is flying at {speed_mph} miles per hour - super fast!"
    else:
        return f"This plane is flying at {speed_mph} miles per hour - faster than most cars can go!"

def get_distance_description(distance_nm: Optional[float]) -> str:
    """Get a kid-friendly distance description."""
    if not distance_nm:
        return "The plane is flying nearby!"
    
    distance_miles = round(distance_nm * 1.15078, 1)
    
    if distance_miles < 1:
        return f"The plane is very close - less than 1 mile away!"
    elif distance_miles < 5:
        return f"The plane is {distance_miles} miles away - that's close!"
    elif distance_miles < 10:
        return f"The plane is {distance_miles} miles away - you can see it in the sky!"
    else:
        return f"The plane is {distance_miles} miles away - flying high above!"

def get_random_general_fact() -> str:
    """Get a random general aviation fact."""
    import random
    return random.choice(GENERAL_FACTS)

def get_educational_content(flight_info: dict) -> dict:
    """Get all educational content for a flight."""
    aircraft_type = flight_info.get('aircraft_type', '')
    airline = flight_info.get('airline', '')
    speed_knots = flight_info.get('speed_knots')
    distance_nm = flight_info.get('distance_nm')
    
    aircraft_facts = get_aircraft_fact(aircraft_type)
    airline_facts = get_airline_fact(airline)
    
    return {
        "aircraft": {
            "name": aircraft_facts["name"],
            "fact": aircraft_facts["facts"][0],  # Get first fact
            "emoji": aircraft_facts["emoji"]
        },
        "airline": {
            "name": airline_facts["name"],
            "fact": airline_facts["facts"][0],  # Get first fact
            "emoji": airline_facts["emoji"]
        },
        "speed": get_speed_comparison(speed_knots),
        "distance": get_distance_description(distance_nm),
        "general_fact": get_random_general_fact()
    }

