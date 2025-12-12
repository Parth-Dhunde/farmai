# FarmAI - Agricultural Intelligence Ecosystem

**Real-time crop recommendations, disease detection, and smart farming insights powered by AI**

## Quick Start

### Prerequisites
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Set Up Real-Time Weather Data (Recommended)
```bash
# Run the setup script
python setup_weather_api.py

# Get free API key from OpenWeatherMap:
# 1. Go to https://openweathermap.org/api
# 2. Sign up for free account
# 3. Copy your API key
# 4. Edit .streamlit/secrets.toml with your key
# 5. Get 1000 free API calls per day!
```

### Launch Apps

#### Launch Both Apps (Recommended)
```bash
# Terminal 1 - Streamlit Dashboard
venv\Scripts\activate
streamlit run streamlit_app_fixed.py

# Terminal 2 - Chainlit AI Assistant  
venv\Scripts\activate
chainlit run app_fixed.py
```

**Note:** The Streamlit app has a button to automatically start Chainlit when you click "Ask FarmAI"

## Access Your Apps

- **Dashboard**: http://localhost:8501
- **AI Assistant**: http://localhost:8000

## App Integration

FarmAI consists of two complementary applications that work together:

###Streamlit Dashboard
- **Location-based insights** for Indian states and cities
- **Real-time weather monitoring** and soil analysis
- **Crop recommendations** based on season, soil, and weather
- **Disease risk alerts** and preventive measures
- **Market insights** and pricing trends
- **Smart farming tips** and best practices

###Chainlit AI Assistant
- **Personalized farming advice** through chat
- **Plant disease detection** by uploading images
- **Specific crop queries** and troubleshooting
- **Educational content** and learning resources
- **Interactive AI-powered** recommendations

##Location-Based Features

### Supported Indian States
- **Maharashtra** - Black soil, cotton, sugarcane
- **Karnataka** - Red soil, pulses, oilseeds  
- **Tamil Nadu** - Alluvial soil, rice, maize
- **Punjab** - Alluvial soil, wheat, rice
- **Gujarat** - Black soil, cotton, groundnut
- **Rajasthan** - Desert soil, bajra, jowar
- **Uttar Pradesh** - Alluvial soil, all major crops
- **West Bengal** - Alluvial soil, rice, jute
- **And 20+ more states** with detailed data

### Real-Time Data Sources
- **🌤️ Live Weather Data** from OpenWeatherMap API
- **📊 5-Day Forecast** with temperature and humidity charts
- **🌡️ Real-time Metrics** (temperature, humidity, wind, pressure)
- **🌱 Soil characteristics** and fertility analysis
- **🌾 Seasonal crop cycles** (Kharif, Rabi, Summer)
- **🚨 Disease risk assessment** based on conditions
- **📈 Market trends** and pricing insights

## 🚨 Smart Alerts & Recommendations

### Priority-Based Alerts
- **🔴 High Priority**: Temperature extremes, disease outbreaks
- **🟡 Medium Priority**: Humidity issues, soil pH problems  
- **🟢 Low Priority**: Seasonal information, best practices

### Disease Risk Monitoring
- **Fungal Diseases**: High humidity + warm temperature
- **Bacterial Blight**: Hot + humid conditions
- **Downy Mildew**: Cool + humid conditions

### Real-Time Actions
- **Irrigation adjustments** based on weather
- **Fertilizer recommendations** based on soil
- **Pest control measures** based on conditions
- **Planting timing** based on season

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.8+
- Windows/Linux/macOS

### Setup Steps
```bash
# 1. Clone the repository
git clone <your-repo-url>
cd FarmAI

# 2. Create virtual environment
python -m venv venv

# 3. Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Launch the ecosystem
# See "Launch Apps" section above
```

### Dependencies
```
chainlit>=0.7.0
torch>=2.0.0
torchvision>=0.15.0
pillow>=9.0.0
huggingface_hub>=0.16.0
streamlit>=1.48.0
```

## 📱 How to Use Both Apps Together

### 1. **Start with the Dashboard**
- Select your state and city
- Review real-time weather and soil data
- Check crop recommendations for your area
- Monitor disease risk alerts

### 2. **Switch to AI Assistant**
- Ask specific questions about your crops
- Upload plant images for disease detection
- Get personalized farming advice
- Learn about best practices

### 3. **Cross-Reference Information**
- Use dashboard data to ask better AI questions
- Validate AI recommendations with real-time data
- Get comprehensive insights from both sources

## 🌾 Crop Recommendation System

### Season-Based Recommendations
- **Kharif (June-September)**: Rice, Cotton, Sugarcane, Maize
- **Rabi (October-March)**: Wheat, Barley, Mustard, Chickpea
- **Summer (March-June)**: Vegetables, Pulses, Fodder

### Soil-Specific Crops
- **Black Soil**: Cotton, Sugarcane, Soybean
- **Red Soil**: Pulses, Oilseeds, Ragi
- **Alluvial Soil**: All major crops, high fertility
- **Desert Soil**: Bajra, Jowar, Drought-resistant crops

### Weather-Adaptive Suggestions
- **High Temperature**: Heat-tolerant varieties, increased irrigation
- **Low Temperature**: Cold-tolerant varieties, frost protection
- **High Humidity**: Disease-resistant varieties, ventilation
- **Low Humidity**: Drought-resistant varieties, mulching

## 🔍 Disease Detection Features

### Supported Plant Types
- **Grains**: Rice, Wheat, Maize, Barley
- **Pulses**: Chickpea, Lentil, Peas, Beans
- **Oilseeds**: Mustard, Sunflower, Groundnut
- **Vegetables**: Tomato, Potato, Onion, Cabbage
- **Fruits**: Apple, Mango, Banana, Citrus

### Detection Capabilities
- **Fungal Infections**: Powdery mildew, rust, blight
- **Bacterial Diseases**: Bacterial blight, soft rot
- **Viral Infections**: Mosaic virus, leaf curl
- **Nutrient Deficiencies**: Nitrogen, phosphorus, potassium
- **Pest Damage**: Aphids, caterpillars, mites

## 📊 Data Sources & Accuracy

### Weather Data
- **Temperature**: Real-time monitoring with alerts
- **Humidity**: Disease risk assessment
- **Rainfall**: Irrigation planning
- **Wind**: Spray timing recommendations

### Soil Analysis
- **pH Levels**: Crop suitability assessment
- **Nutrient Content**: Fertilizer recommendations
- **Organic Matter**: Soil health scoring
- **Texture**: Water retention analysis

### Market Intelligence
- **Current Prices**: Real-time market data
- **Price Trends**: Historical analysis
- **Demand Forecast**: Planting decisions
- **Transportation**: Cost optimization

## 🚀 Advanced Features

### Smart Irrigation
- **Weather-based scheduling**
- **Soil moisture monitoring**
- **Crop water requirements**
- **Efficiency optimization**

### Pest Management
- **Early warning systems**
- **Integrated pest management**
- **Biological control methods**
- **Chemical application timing**

### Yield Optimization
- **Growth stage monitoring**
- **Nutrient timing**
- **Harvest planning**
- **Post-harvest management**

## 🔧 Troubleshooting

### Common Issues
1. **Model Loading Errors**: Check internet connection for Hugging Face downloads
2. **Port Conflicts**: Ensure ports 8000 and 8501 are available
3. **Dependency Issues**: Reinstall requirements.txt
4. **Virtual Environment**: Always activate before running

### Performance Tips
- **Close other applications** to free up memory
- **Use SSD storage** for faster model loading
- **Stable internet** for real-time data updates
- **Regular updates** for latest features

## 📈 Future Enhancements

### Planned Features
- **Satellite imagery integration**
- **IoT sensor connectivity**
- **Machine learning model updates**
- **Mobile app development**
- **Multi-language support**
- **Advanced analytics dashboard**

### API Integrations
- **Weather APIs** for hyperlocal data
- **Soil testing labs** for accurate analysis
- **Market data providers** for real-time pricing
- **Government databases** for policy updates

## 🤝 Contributing

We welcome contributions! Please see our contributing guidelines for:
- **Bug reports** and feature requests
- **Code contributions** and improvements
- **Documentation** updates
- **Testing** and quality assurance

## 📞 Support & Contact

- **Technical Support**: support@farmai.com
- **Feature Requests**: features@farmai.com
- **Bug Reports**: bugs@farmai.com
- **Documentation**: docs@farmai.com

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

**🌾 FarmAI - Empowering farmers with data-driven decisions and AI-powered insights**

*Built with ❤️ for the agricultural community*
