import requests
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import datetime
import os
import math

def fetch_weather_data(city_name, api_key):
    """Fetches weather data from OpenWeatherMap API."""
    if not api_key or api_key == "YOUR_API_KEY_HERE":
        print("Using mock data as no valid API key was provided.")
        return get_mock_weather_data(city_name)
        
    url = f"http://api.openweathermap.org/data/2.5/forecast?q={city_name}&appid={api_key}&units=metric"
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error fetching data for {city_name}: {e}")
        print("Falling back to mock data.")
        return get_mock_weather_data(city_name)

def get_mock_weather_data(city_name):
    """Provides mock 5-day forecast data for demonstration purposes."""
    base_time = int(datetime.datetime.now().timestamp())
    mock_list = []
    
    # Generate 5 days of forecast every 3 hours (40 data points)
    for i in range(40):
        time_offset = i * 3 * 3600
        hour_of_day = ((base_time + time_offset) % 86400) / 3600
        
        # Simple temperature variation simulating day and night
        temp_variation = math.sin((hour_of_day - 6) * math.pi / 12) * 5
        
        mock_list.append({
            "dt": base_time + time_offset,
            "main": {
                "temp": 20 + temp_variation,
                "humidity": 50 + int(temp_variation * 2)
            },
            "weather": [{"description": "clear sky"}]
        })
        
    return {
        "city": {"name": city_name},
        "list": mock_list
    }

def process_weather_data(data):
    """Processes raw API data into a clean Pandas DataFrame."""
    if not data or "list" not in data:
        return None
        
    processed_data = []
    for item in data["list"]:
        dt = datetime.datetime.fromtimestamp(item["dt"])
        temp = item["main"]["temp"]
        humidity = item["main"]["humidity"]
        desc = item["weather"][0]["description"]
        
        processed_data.append({
            "Datetime": dt,
            "Temperature (C)": temp,
            "Humidity (%)": humidity,
            "Description": desc
        })
        
    df = pd.DataFrame(processed_data)
    return df

def create_visualization(df, city_name, output_dir="."):
    """Creates a dashboard with multiple visualizations and saves it."""
    # Set the visual style of the plots
    sns.set_theme(style="darkgrid")
    
    # Create a 2-subplot figure
    fig, axes = plt.subplots(2, 1, figsize=(12, 10))
    fig.suptitle(f"5-Day Weather Forecast Dashboard for {city_name}", fontsize=16)
    
    # 1st Plot: Temperature over time
    sns.lineplot(ax=axes[0], data=df, x="Datetime", y="Temperature (C)", marker="o", color="coral")
    axes[0].set_title("Temperature Variation", fontsize=14)
    axes[0].set_ylabel("Temperature (°C)", fontsize=12)
    axes[0].set_xlabel("")
    axes[0].tick_params(axis='x', rotation=45)
    
    # 2nd Plot: Humidity over time
    sns.lineplot(ax=axes[1], data=df, x="Datetime", y="Humidity (%)", marker="s", color="teal")
    axes[1].set_title("Humidity Variation", fontsize=14)
    axes[1].set_ylabel("Humidity (%)", fontsize=12)
    axes[1].set_xlabel("Date and Time", fontsize=12)
    axes[1].tick_params(axis='x', rotation=45)
    
    plt.tight_layout()
    
    # Ensure output directory exists before saving
    os.makedirs(output_dir, exist_ok=True)
    
    # Save the generated dashboard as an image
    output_path = os.path.join(output_dir, f"{city_name}_weather_dashboard.png")
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    print(f"Dashboard saved successfully to: {output_path}")
    
    # Display the plot
    plt.show()

if __name__ == "__main__":
    print("--- OpenWeatherMap API Visualization Task ---")
    
    # Set the provided API key
    api_key = "AIzaSyCbYpuS8uqVkZtOJ2ruY8tjyRKhUwAm0r4"
    city = input("Enter city name (e.g., London, Tokyo): ").strip()
    
    if not city:
        city = "London"
        
    print(f"\nFetching weather forecast data for {city}...")
    
    # Step 1: Fetch the data
    raw_data = fetch_weather_data(city, api_key)
    
    # Step 2: Process the Data
    df = process_weather_data(raw_data)
    
    if df is not None and not df.empty:
        # Step 3: Visualize the Data
        print("Generating visualization dashboard...")
        # Save output in the same directory as the script
        script_dir = os.path.dirname(os.path.abspath(__file__))
        create_visualization(df, city, output_dir=script_dir)
    else:
        print("Failed to process weather data.")
