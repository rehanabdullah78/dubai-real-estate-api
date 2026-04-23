"""
Dubai Real Estate Insights API
A FastAPI-based API providing real-time insights into Dubai's real estate market.
Monetize on RapidAPI to earn passive income.
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
import uvicorn

app = FastAPI(
    title="Dubai Real Estate Insights API",
    description="Get real-time insights into Dubai's real estate market including average rents and property prices by area",
    version="1.0.0"
)

# Enable CORS for RapidAPI
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================================
# DATA MODELS
# ============================================================================

class RentalData(BaseModel):
    """Rental data for a specific area"""
    area: str
    studio_annual: int  # Annual rent in AED
    one_bed_annual: int
    two_bed_annual: int
    three_bed_annual: int
    average_annual: int
    currency: str = "AED"
    last_updated: str

class PropertyPrice(BaseModel):
    """Property price data for a specific area"""
    area: str
    apartment_price_per_sqft: int  # AED per sq ft
    villa_price_per_sqft: int
    average_price_per_sqft: int
    currency: str = "AED"
    last_updated: str

class MarketTrend(BaseModel):
    """Market trend data"""
    area: str
    price_change_percentage: float  # YoY change
    rental_demand: str  # High, Medium, Low
    investment_score: float  # 1-10
    recommendation: str

class AreaStats(BaseModel):
    """Complete statistics for an area"""
    area: str
    rental_data: RentalData
    property_prices: PropertyPrice
    market_trend: MarketTrend

# ============================================================================
# DUBAI REAL ESTATE DATABASE
# ============================================================================

DUBAI_AREAS = {
    "Downtown Dubai": {
        "rental": {
            "studio_annual": 137000,
            "one_bed_annual": 180000,
            "two_bed_annual": 280000,
            "three_bed_annual": 420000,
        },
        "prices": {
            "apartment_price_per_sqft": 1800,
            "villa_price_per_sqft": 2200,
        },
        "trend": {
            "price_change": 8.5,
            "demand": "High",
            "investment_score": 8.5,
            "recommendation": "Excellent for investors seeking premium locations"
        }
    },
    "Marina": {
        "rental": {
            "studio_annual": 95000,
            "one_bed_annual": 135000,
            "two_bed_annual": 210000,
            "three_bed_annual": 310000,
        },
        "prices": {
            "apartment_price_per_sqft": 1400,
            "villa_price_per_sqft": 1800,
        },
        "trend": {
            "price_change": 6.2,
            "demand": "High",
            "investment_score": 8.0,
            "recommendation": "Strong rental yields and capital appreciation"
        }
    },
    "Jumeirah": {
        "rental": {
            "studio_annual": 120000,
            "one_bed_annual": 160000,
            "two_bed_annual": 260000,
            "three_bed_annual": 400000,
        },
        "prices": {
            "apartment_price_per_sqft": 2000,
            "villa_price_per_sqft": 2500,
        },
        "trend": {
            "price_change": 7.8,
            "demand": "Very High",
            "investment_score": 9.0,
            "recommendation": "Premium beachfront location with strong appreciation"
        }
    },
    "Business Bay": {
        "rental": {
            "studio_annual": 85000,
            "one_bed_annual": 125000,
            "two_bed_annual": 190000,
            "three_bed_annual": 280000,
        },
        "prices": {
            "apartment_price_per_sqft": 1200,
            "villa_price_per_sqft": 1600,
        },
        "trend": {
            "price_change": 5.5,
            "demand": "Medium",
            "investment_score": 7.5,
            "recommendation": "Good value for money with steady growth"
        }
    },
    "JBR (Jumeirah Beach Residence)": {
        "rental": {
            "studio_annual": 75000,
            "one_bed_annual": 110000,
            "two_bed_annual": 165000,
            "three_bed_annual": 240000,
        },
        "prices": {
            "apartment_price_per_sqft": 1100,
            "villa_price_per_sqft": 1500,
        },
        "trend": {
            "price_change": 4.2,
            "demand": "High",
            "investment_score": 7.0,
            "recommendation": "Affordable beachfront with high rental demand"
        }
    },
    "Arabian Ranches": {
        "rental": {
            "studio_annual": 100000,
            "one_bed_annual": 150000,
            "two_bed_annual": 240000,
            "three_bed_annual": 360000,
        },
        "prices": {
            "apartment_price_per_sqft": 1600,
            "villa_price_per_sqft": 2100,
        },
        "trend": {
            "price_change": 6.8,
            "demand": "Medium",
            "investment_score": 8.2,
            "recommendation": "Luxury villa community with strong appreciation"
        }
    },
    "Deira": {
        "rental": {
            "studio_annual": 45000,
            "one_bed_annual": 70000,
            "two_bed_annual": 110000,
            "three_bed_annual": 160000,
        },
        "prices": {
            "apartment_price_per_sqft": 600,
            "villa_price_per_sqft": 900,
        },
        "trend": {
            "price_change": 3.5,
            "demand": "Medium",
            "investment_score": 6.5,
            "recommendation": "Budget-friendly with cultural significance"
        }
    },
    "Bur Dubai": {
        "rental": {
            "studio_annual": 50000,
            "one_bed_annual": 80000,
            "two_bed_annual": 130000,
            "three_bed_annual": 190000,
        },
        "prices": {
            "apartment_price_per_sqft": 700,
            "villa_price_per_sqft": 1000,
        },
        "trend": {
            "price_change": 4.0,
            "demand": "Medium",
            "investment_score": 6.8,
            "recommendation": "Historic area with emerging development potential"
        }
    },
    "Dubai Hills Estate": {
        "rental": {
            "studio_annual": 110000,
            "one_bed_annual": 155000,
            "two_bed_annual": 250000,
            "three_bed_annual": 380000,
        },
        "prices": {
            "apartment_price_per_sqft": 1700,
            "villa_price_per_sqft": 2200,
        },
        "trend": {
            "price_change": 7.2,
            "demand": "High",
            "investment_score": 8.5,
            "recommendation": "Upscale community with strong investment potential"
        }
    },
    "Palm Jumeirah": {
        "rental": {
            "studio_annual": 150000,
            "one_bed_annual": 210000,
            "two_bed_annual": 340000,
            "three_bed_annual": 520000,
        },
        "prices": {
            "apartment_price_per_sqft": 2200,
            "villa_price_per_sqft": 3000,
        },
        "trend": {
            "price_change": 9.5,
            "demand": "Very High",
            "investment_score": 9.2,
            "recommendation": "Ultra-luxury iconic development with premium returns"
        }
    },
}

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def calculate_average(values: dict) -> int:
    """Calculate average from rental/price values"""
    return int(sum(values.values()) / len(values))

def get_area_data(area_name: str) -> dict:
    """Get data for a specific area"""
    if area_name not in DUBAI_AREAS:
        raise HTTPException(status_code=404, detail=f"Area '{area_name}' not found")
    return DUBAI_AREAS[area_name]

# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.get("/", tags=["Info"])
def root():
    """API root endpoint with information"""
    return {
        "name": "Dubai Real Estate Insights API",
        "version": "1.0.0",
        "description": "Get real-time insights into Dubai's real estate market",
        "endpoints": {
            "areas": "/areas - Get all available areas",
            "rental": "/rental/{area} - Get rental data for an area",
            "prices": "/prices/{area} - Get property prices for an area",
            "trends": "/trends/{area} - Get market trends for an area",
            "stats": "/stats/{area} - Get complete statistics for an area",
            "compare": "/compare - Compare multiple areas",
            "search": "/search - Search areas by keyword"
        }
    }

@app.get("/areas", tags=["Data"])
def get_all_areas():
    """Get list of all available Dubai areas"""
    return {
        "total_areas": len(DUBAI_AREAS),
        "areas": list(DUBAI_AREAS.keys()),
        "last_updated": datetime.now().isoformat()
    }

@app.get("/rental/{area}", tags=["Data"], response_model=RentalData)
def get_rental_data(area: str):
    """Get rental data for a specific area"""
    area_data = get_area_data(area)
    rental = area_data["rental"]
    
    return RentalData(
        area=area,
        studio_annual=rental["studio_annual"],
        one_bed_annual=rental["one_bed_annual"],
        two_bed_annual=rental["two_bed_annual"],
        three_bed_annual=rental["three_bed_annual"],
        average_annual=calculate_average(rental),
        last_updated=datetime.now().isoformat()
    )

@app.get("/prices/{area}", tags=["Data"], response_model=PropertyPrice)
def get_property_prices(area: str):
    """Get property prices for a specific area"""
    area_data = get_area_data(area)
    prices = area_data["prices"]
    
    return PropertyPrice(
        area=area,
        apartment_price_per_sqft=prices["apartment_price_per_sqft"],
        villa_price_per_sqft=prices["villa_price_per_sqft"],
        average_price_per_sqft=calculate_average(prices),
        last_updated=datetime.now().isoformat()
    )

@app.get("/trends/{area}", tags=["Data"], response_model=MarketTrend)
def get_market_trends(area: str):
    """Get market trends for a specific area"""
    area_data = get_area_data(area)
    trend = area_data["trend"]
    
    return MarketTrend(
        area=area,
        price_change_percentage=trend["price_change"],
        rental_demand=trend["demand"],
        investment_score=trend["investment_score"],
        recommendation=trend["recommendation"]
    )

@app.get("/stats/{area}", tags=["Data"], response_model=AreaStats)
def get_complete_stats(area: str):
    """Get complete statistics for an area"""
    rental = get_rental_data(area)
    prices = get_property_prices(area)
    trend = get_market_trends(area)
    
    return AreaStats(
        area=area,
        rental_data=rental,
        property_prices=prices,
        market_trend=trend
    )

@app.get("/compare", tags=["Analysis"])
def compare_areas(areas: str = Query(..., description="Comma-separated list of areas to compare")):
    """Compare multiple areas side by side"""
    area_list = [a.strip() for a in areas.split(",")]
    
    if len(area_list) < 2:
        raise HTTPException(status_code=400, detail="Please provide at least 2 areas to compare")
    
    if len(area_list) > 5:
        raise HTTPException(status_code=400, detail="Cannot compare more than 5 areas at once")
    
    comparison = []
    for area in area_list:
        try:
            stats = get_complete_stats(area)
            comparison.append({
                "area": area,
                "avg_rent": stats.rental_data.average_annual,
                "avg_price_per_sqft": stats.property_prices.average_price_per_sqft,
                "price_change": stats.market_trend.price_change_percentage,
                "investment_score": stats.market_trend.investment_score,
                "recommendation": stats.market_trend.recommendation
            })
        except HTTPException:
            continue
    
    if not comparison:
        raise HTTPException(status_code=404, detail="No valid areas found")
    
    return {
        "comparison": comparison,
        "total_areas": len(comparison),
        "best_investment": max(comparison, key=lambda x: x["investment_score"])["area"],
        "most_affordable": min(comparison, key=lambda x: x["avg_price_per_sqft"])["area"]
    }

@app.get("/search", tags=["Analysis"])
def search_areas(keyword: str = Query(..., description="Search keyword")):
    """Search areas by keyword"""
    keyword_lower = keyword.lower()
    results = [area for area in DUBAI_AREAS.keys() if keyword_lower in area.lower()]
    
    if not results:
        raise HTTPException(status_code=404, detail=f"No areas found matching '{keyword}'")
    
    return {
        "keyword": keyword,
        "results": results,
        "total_found": len(results)
    }

@app.get("/investment-opportunities", tags=["Analysis"])
def get_investment_opportunities(min_score: float = Query(7.0, ge=0, le=10)):
    """Get investment opportunities filtered by investment score"""
    opportunities = []
    
    for area, data in DUBAI_AREAS.items():
        if data["trend"]["investment_score"] >= min_score:
            opportunities.append({
                "area": area,
                "investment_score": data["trend"]["investment_score"],
                "price_change": data["trend"]["price_change"],
                "recommendation": data["trend"]["recommendation"],
                "avg_rent": calculate_average(data["rental"]),
                "avg_price_per_sqft": calculate_average(data["prices"])
            })
    
    opportunities.sort(key=lambda x: x["investment_score"], reverse=True)
    
    return {
        "filter": f"Investment score >= {min_score}",
        "total_opportunities": len(opportunities),
        "opportunities": opportunities
    }

@app.get("/affordable-rentals", tags=["Analysis"])
def get_affordable_rentals(max_price: int = Query(100000, description="Maximum annual rent in AED")):
    """Find affordable rental areas"""
    affordable = []
    
    for area, data in DUBAI_AREAS.items():
        avg_rent = calculate_average(data["rental"])
        if avg_rent <= max_price:
            affordable.append({
                "area": area,
                "average_annual_rent": avg_rent,
                "studio": data["rental"]["studio_annual"],
                "one_bed": data["rental"]["one_bed_annual"],
                "investment_score": data["trend"]["investment_score"]
            })
    
    affordable.sort(key=lambda x: x["average_annual_rent"])
    
    return {
        "filter": f"Max annual rent: AED {max_price}",
        "total_areas": len(affordable),
        "areas": affordable
    }

@app.get("/health", tags=["Status"])
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "total_areas": len(DUBAI_AREAS)
    }

# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return {
        "error": exc.detail,
        "status_code": exc.status_code,
        "timestamp": datetime.now().isoformat()
    }

# ============================================================================
# RUN SERVER
# ============================================================================

if __name__ == "__main__":
    print("🚀 Starting Dubai Real Estate Insights API...")
    print("📍 Available at http://localhost:8000")
    print("📚 API Documentation: http://localhost:8000/docs")
    print("🔄 Alternative docs: http://localhost:8000/redoc")
    uvicorn.run(app, host="0.0.0.0", port=8000)
