"""
Agricultural knowledge base for plant disease treatment and prevention.
Contains structured information about common plant diseases.
"""

from typing import Dict, List, Any
import json


# Comprehensive plant disease knowledge base
PLANT_DISEASE_KNOWLEDGE = {
    "Apple___Apple_scab": {
        "crop": "Apple",
        "disease": "Apple Scab",
        "pathogen": "Venturia inaequalis (fungus)",
        "symptoms": [
            "Olive-green to black spots on leaves, fruit, and twigs",
            "Spots become velvety with fungal spores",
            "Leaves may yellow and drop prematurely",
            "Fruit develops corky, cracked lesions"
        ],
        "causes": [
            "Fungal spores overwinter in fallen leaves",
            "Wet, cool spring weather (55-75°F) favors infection",
            "Prolonged leaf wetness (6+ hours) required for infection",
            "Susceptible cultivars more severely affected"
        ],
        "organic_treatments": [
            "Remove and destroy fallen leaves in autumn",
            "Apply sulfur or copper-based fungicides early season",
            "Use neem oil as preventive spray",
            "Plant resistant varieties (Liberty, Freedom, Enterprise)",
            "Prune for air circulation and sunlight penetration"
        ],
        "chemical_treatments": [
            "Captan, mancozeb, or myclobutanil at green tip to petal fall",
            "Rotate fungicide classes (FRAC codes) to prevent resistance",
            "Apply at 7-10 day intervals during wet periods",
            "Follow label rates and pre-harvest intervals strictly"
        ],
        "prevention": [
            "Choose scab-resistant cultivars",
            "Rake and destroy fallen leaves",
            "Prune for open canopy",
            "Avoid overhead irrigation",
            "Apply dormant oil in late winter"
        ],
        "severity": "moderate",
        "sources": [
            "Cornell University Plant Disease Diagnostic Clinic",
            "University of Minnesota Extension",
            "FAO Plant Protection Bulletin"
        ]
    },
    "Tomato___Late_blight": {
        "crop": "Tomato",
        "disease": "Late Blight",
        "pathogen": "Phytophthora infestans (oomycete)",
        "symptoms": [
            "Water-soaked lesions on leaves, rapidly expanding",
            "White fuzzy growth on underside of lesions (sporangia)",
            "Brown lesions on stems and fruit",
            "Plant can collapse within days in favorable conditions"
        ],
        "causes": [
            "Cool (60-70°F), wet, humid conditions",
            "Spores spread by wind and rain splash",
            "Infected seed tubers or volunteer plants",
            "Cull piles and compost can harbor pathogen"
        ],
        "organic_treatments": [
            "Remove and destroy infected plants immediately",
            "Copper-based fungicides (preventive only)",
            "Plant resistant varieties (Defiant, Mountain Magic, Iron Lady)",
            "Use mulch to reduce soil splash",
            "Stake and prune for air circulation"
        ],
        "chemical_treatments": [
            "Chlorothalonil, mancozeb, or copper products preventively",
            "Specialized oomycete fungicides (mandipropamid, cyazofamid)",
            "Apply before symptoms appear in high-risk conditions",
            "Rotate modes of action (FRAC groups 4, 11, 21, 27, 28, 40, 43, 45, 49)"
        ],
        "prevention": [
            "Plant certified disease-free seed/transplants",
            "Avoid overhead irrigation",
            "Space plants for good air flow",
            "Remove volunteer tomatoes and potatoes",
            "Monitor weather alerts for late blight risk"
        ],
        "severity": "critical",
        "sources": [
            "USABlight.org - National Late Blight Tracking",
            "Cornell Vegetable MD Online",
            "University of Wisconsin Plant Disease Diagnostics"
        ]
    },
    "Tomato___Early_blight": {
        "crop": "Tomato",
        "disease": "Early Blight",
        "pathogen": "Alternaria solani (fungus)",
        "symptoms": [
            "Concentric ring lesions on lower leaves first (target spots)",
            "Yellow halos around dark brown lesions",
            "Lesions may merge, causing leaf death",
            "Stem lesions at soil line (collar rot)",
            "Fruit rot at stem end with concentric rings"
        ],
        "causes": [
            "Warm (75-85°F), humid conditions",
            "Pathogen overwinters in crop debris and soil",
            "Spread by wind, rain, tools, and insects",
            "Stressed plants (nutrient deficiency, drought) more susceptible"
        ],
        "organic_treatments": [
            "Remove lower infected leaves",
            "Mulch to reduce soil splash",
            "Copper or sulfur fungicides",
            "Bacillus subtilis or Bacillus amyloliquefaciens products",
            "Neem oil applications"
        ],
        "chemical_treatments": [
            "Chlorothalonil, mancozeb, azoxystrobin, or boscalid",
            "Rotate FRAC groups (M5, 11, 7, 3, 7+11)",
            "Apply at first sign, repeat 7-14 days",
            "Tank mix protectant + systemic for resistance management"
        ],
        "prevention": [
            "Crop rotation (3 years from solanaceous crops)",
            "Stake/trellis plants, prune lower leaves",
            "Drip irrigation instead of overhead",
            "Balanced fertilization (avoid excess nitrogen)",
            "Use resistant/tolerant varieties"
        ],
        "severity": "moderate",
        "sources": [
            "UC IPM Pest Management Guidelines",
            "North Carolina State Extension",
            "Ohio State University Vegetable Pathology"
        ]
    },
    "Potato___Late_blight": {
        "crop": "Potato",
        "disease": "Late Blight",
        "pathogen": "Phytophthora infestans (oomycete)",
        "symptoms": [
            "Dark water-soaked lesions on leaves with white sporulation",
            "Brown, firm rot on tubers (firm, not soft)",
            "Rapid field destruction in cool, wet weather",
            "Distinctive odor in advanced infections"
        ],
        "causes": [
            "Cool (50-70°F), wet conditions (90%+ humidity)",
            "Infected seed tubers, cull piles, volunteers",
            "Wind-dispersed sporangia travel miles",
            "Overwinters in living tissue only (tubers)"
        ],
        "organic_treatments": [
            "Plant certified disease-free seed",
            "Hill plants well to protect tubers",
            "Copper fungicides preventively",
            "Destroy cull piles and volunteers",
            "Early harvest if disease detected"
        ],
        "chemical_treatments": [
            "Protectant: chlorothalonil, mancozeb, copper",
            "Systemic: mefenoxam (resistance common), cyazofamid, oxathiapiprolin",
            "Weekly applications in high-risk conditions",
            "Rotate FRAC groups religiously"
        ],
        "prevention": [
            "Certified seed only",
            "Eliminate cull piles and volunteers",
            "3-4 year rotation from solanaceous crops",
            "Forecast-based spray programs (Blightcast)",
            "Resistant varieties (Sarpo Mira, Defender, Jacqueline)"
        ],
        "severity": "critical",
        "sources": [
            "USABlight.org",
            "University of Maine Potato Program",
            "AHDB Potatoes (UK)"
        ]
    },
    "Grape___Black_rot": {
        "crop": "Grape",
        "disease": "Black Rot",
        "pathogen": "Guignardia bidwellii (fungus)",
        "symptoms": [
            "Circular tan lesions with dark borders on leaves",
            "Black pycnidia (fruiting bodies) in lesions",
            "Fruit shrivels to black mummies",
            "Lesions on young shoots and tendrils"
        ],
        "causes": [
            "Warm (70-85°F), wet weather",
            "Mummies overwinter on vines and ground",
            "Spores splash-dispersed by rain",
            "Susceptible from bloom to veraison"
        ],
        "organic_treatments": [
            "Remove all mummies from vines and ground",
            "Copper or sulfur sprays from pre-bloom",
            "Prune for air circulation and spray penetration",
            "Liquid lime sulfur at dormant"
        ],
        "chemical_treatments": [
            "Mancozeb, ziram, or captan (protectants)",
            "Myclobutanil, tebuconazole, or difenoconazole (systemic)",
            "Critical sprays: immediate pre-bloom, bloom, post-bloom",
            "Rotate FRAC M3/M4 with FRAC 3"
        ],
        "prevention": [
            "Sanitation - remove all mummies",
            "Canopy management for air flow",
            "Avoid overhead irrigation",
            "Plant resistant varieties where available"
        ],
        "severity": "high",
        "sources": [
            "Cornell Grape IPM",
            "University of Minnesota Grape Extension",
            "Ontario Ministry of Agriculture"
        ]
    },
    "Corn_(maize)___Common_rust_": {
        "crop": "Corn (Maize)",
        "disease": "Common Rust",
        "pathogen": "Puccinia sorghi (fungus)",
        "symptoms": [
            "Small, circular to elongated pustules on leaves",
            "Brick-red to cinnamon-brown spores",
            "Pustules on both leaf surfaces",
            "Severe infection causes leaf death"
        ],
        "causes": [
            "Cool (60-75°F), humid conditions",
            "Spores blow in from southern regions annually",
            "Does not overwinter in temperate zones",
            "Late-planted corn more vulnerable"
        ],
        "organic_treatments": [
            "Plant early to avoid peak spore flights",
            "Resistant hybrids (Rp genes)",
            "No effective organic fungicides for field corn"
        ],
        "chemical_treatments": [
            "Strobilurin (FRAC 11) or triazole (FRAC 3) fungicides",
            "Apply at VT-R1 if rust is active on lower leaves",
            "Scout thresholds: 1-2 pustules/leaf on 50% plants",
            "Economic threshold: 15-20% leaf area affected at R1-R2"
        ],
        "prevention": [
            "Plant resistant hybrids",
            "Early planting",
            "Avoid late planting in rust-prone areas",
            "Monitor southern rust forecasts"
        ],
        "severity": "moderate",
        "sources": [
            "University of Illinois Field Crop Disease",
            "Iowa State University Integrated Crop Management",
            "Purdue Extension Corn Diseases"
        ]
    },
    "Pepper,_bell___Bacterial_spot": {
        "crop": "Pepper, Bell",
        "disease": "Bacterial Spot",
        "pathogen": "Xanthomonas campestris pv. vesicatoria (bacterium)",
        "symptoms": [
            "Small water-soaked lesions on leaves, turning brown",
            "Yellow halos around lesions",
            "Raised, scabby lesions on fruit",
            "Severe defoliation in wet weather"
        ],
        "causes": [
            "Warm (75-86°F), wet conditions",
            "Seed-borne and debris-borne",
            "Spread by rain splash, workers, equipment",
            "Enters through stomata and wounds"
        ],
        "organic_treatments": [
            "Use certified disease-free seed/transplants",
            "Hot water seed treatment (122°F, 25 min)",
            "Copper-based bactericides (limited efficacy)",
            "Remove crop debris promptly",
            "Avoid working in wet fields"
        ],
        "chemical_treatments": [
            "Copper + mancozeb tank mix (synergistic)",
            "Actigard (acibenzolar-S-methyl) - SAR inducer",
            "Streptomycin (transplants only, resistance risk)",
            "Apply preventively before symptoms"
        ],
        "prevention": [
            "2-3 year rotation from solanaceous crops",
            "Drip irrigation, avoid overhead",
            "Resistant varieties (X10R, BSR genes)",
            "Sanitize tools, stakes, equipment",
            "Weed control (nightshades host pathogen)"
        ],
        "severity": "high",
        "sources": [
            "University of Florida Pepper IPM",
            "North Carolina State Vegetable Pathology",
            "Michigan State University Extension"
        ]
    }
}


def get_disease_info(disease_key: str) -> Dict[str, Any]:
    """Get structured disease information by key."""
    return PLANT_DISEASE_KNOWLEDGE.get(disease_key, {})


def search_knowledge(query: str, top_k: int = 5) -> List[Dict[str, Any]]:
    """Simple keyword search in knowledge base."""
    query_lower = query.lower()
    results = []

    for key, info in PLANT_DISEASE_KNOWLEDGE.items():
        score = 0
        # Check disease name
        if info['disease'].lower() in query_lower:
            score += 10
        # Check crop
        if info['crop'].lower() in query_lower:
            score += 5
        # Check symptoms
        for symptom in info.get('symptoms', []):
            if any(word in symptom.lower() for word in query_lower.split()):
                score += 2
        # Check treatments
        for treatment in info.get('organic_treatments', []) + info.get('chemical_treatments', []):
            if any(word in treatment.lower() for word in query_lower.split()):
                score += 1

        if score > 0:
            result = info.copy()
            result['disease_key'] = key
            result['relevance_score'] = score
            results.append(result)

    # Sort by relevance
    results.sort(key=lambda x: x['relevance_score'], reverse=True)
    return results[:top_k]


def get_all_diseases() -> List[str]:
    """Get list of all disease keys in knowledge base."""
    return list(PLANT_DISEASE_KNOWLEDGE.keys())


def export_knowledge_base(output_path: str):
    """Export knowledge base to JSON file."""
    with open(output_path, 'w') as f:
        json.dump(PLANT_DISEASE_KNOWLEDGE, f, indent=2)


if __name__ == "__main__":
    # Test search
    results = search_knowledge("tomato late blight treatment")
    for r in results:
        print(f"{r['crop']} - {r['disease']}: score={r['relevance_score']}")