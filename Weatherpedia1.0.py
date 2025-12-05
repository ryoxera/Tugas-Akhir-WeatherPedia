import tkinter as tk
from tkinter import ttk, messagebox
import requests
import json
from datetime import datetime
import threading
import sqlite3
from abc import ABC, abstractmethod
import os

# ==================== DATABASE MANAGER ====================
class DatabaseManager:
    """Class untuk mengelola database SQLite"""
    
    def __init__(self, db_name="weatherpedia.db"):
        self.db_name = db_name
        self.init_database()
    
    def init_database(self):
        """Inisialisasi database dan tabel"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        # Tabel untuk menyimpan daftar kota
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS cities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                country TEXT DEFAULT 'ID',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Tabel untuk menyimpan history statistik
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS weather_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                city_name TEXT NOT NULL,
                temperature_c REAL NOT NULL,
                temperature_f REAL NOT NULL,
                humidity INTEGER NOT NULL,
                condition TEXT NOT NULL,
                wind_speed REAL NOT NULL,
                pressure REAL NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Tabel untuk menyimpan history permintaan
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS request_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                total_cities INTEGER NOT NULL,
                success_count INTEGER NOT NULL,
                error_count INTEGER NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def get_all_cities(self):
        """Ambil semua kota dari database"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM cities ORDER BY name")
        cities = [row[0] for row in cursor.fetchall()]
        conn.close()
        return cities
    
    def add_city(self, city_name):
        """Tambah kota baru ke database"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO cities (name) VALUES (?)", (city_name,))
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            conn.close()
            return False  # Kota sudah ada
    
    def remove_city(self, city_name):
        """Hapus kota dari database"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM cities WHERE name = ?", (city_name,))
        conn.commit()
        conn.close()
    
    def save_weather_data(self, weather_data):
        """Simpan data cuaca ke history"""
        if not weather_data['success']:
            return
        
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO weather_history 
            (city_name, temperature_c, temperature_f, humidity, condition, wind_speed, pressure)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            weather_data['kota'],
            weather_data['suhu'],
            weather_data['suhu_f'],
            weather_data['kelembaban'],
            weather_data['deskripsi'],
            weather_data['angin'],
            weather_data['tekanan']
        ))
        conn.commit()
        conn.close()
    
    def save_request_history(self, total_cities, success_count, error_count):
        """Simpan history permintaan"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO request_history (total_cities, success_count, error_count)
            VALUES (?, ?, ?)
        ''', (total_cities, success_count, error_count))
        conn.commit()
        conn.close()
    
    def get_weather_history(self, city_name=None, limit=50):
        """Ambil history cuaca"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        if city_name:
            cursor.execute('''
                SELECT * FROM weather_history 
                WHERE city_name = ? 
                ORDER BY timestamp DESC 
                LIMIT ?
            ''', (city_name, limit))
        else:
            cursor.execute('''
                SELECT * FROM weather_history 
                ORDER BY timestamp DESC 
                LIMIT ?
            ''', (limit,))
        
        history = cursor.fetchall()
        conn.close()
        return history
    
    def get_request_history(self, limit=20):
        """Ambil history permintaan"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM request_history 
            ORDER BY timestamp DESC 
            LIMIT ?
        ''', (limit,))
        history = cursor.fetchall()
        conn.close()
        return history
    
    def get_city_statistics(self, city_name, days=7):
        """Ambil statistik kota dalam beberapa hari terakhir"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT 
                AVG(temperature_c) as avg_temp_c,
                AVG(temperature_f) as avg_temp_f,
                AVG(humidity) as avg_humidity,
                COUNT(*) as data_count
            FROM weather_history 
            WHERE city_name = ? 
            AND timestamp >= datetime('now', ?)
        ''', (city_name, f'-{days} days'))
        
        stats = cursor.fetchone()
        conn.close()
        return stats

# ==================== MODUL 3: PERULANGAN ====================
class WeatherDataProcessor:
    """MODUL 3: Class untuk demonstrasi berbagai jenis perulangan"""
    
    def process_multiple_cities(self, cities_data):
        """MODUL 3: FOR LOOP - Memproses data multiple kota"""
        processed_data = []
        
        # MODUL 3: For loop melalui list cities_data
        for city_data in cities_data:
            if city_data['success']:
                processed_city = {
                    'kota': city_data['kota'],
                    'suhu': city_data['suhu'],
                    'kondisi': city_data['deskripsi'],
                    'status': 'Berhasil'
                }
                processed_data.append(processed_city)
        
        return processed_data
    
    def calculate_statistics(self, weather_data):
        """MODUL 3: WHILE LOOP - Menghitung statistik cuaca"""
        total_temp = 0
        total_humidity = 0
        count = 0
        i = 0
        
        # MODUL 3: While loop dengan counter
        while i < len(weather_data):
            if weather_data[i]['success']:
                total_temp += weather_data[i]['suhu']
                total_humidity += weather_data[i]['kelembaban']
                count += 1
            i += 1
        
        avg_temp = total_temp / count if count > 0 else 0
        avg_humidity = total_humidity / count if count > 0 else 0
        
        return {
            'rata_rata_suhu': round(avg_temp, 1),
            'rata_rata_kelembaban': round(avg_humidity, 1),
            'total_kota': count
        }
    
    def find_extreme_conditions(self, weather_data):
        """MODUL 3: NESTED LOOP - Mencari kondisi ekstrem"""
        hottest_temp = -100
        coldest_temp = 100
        hottest_city = ""
        coldest_city = ""
        
        # MODUL 3: Loop melalui data cuaca
        for data in weather_data:
            if not data['success']:
                continue  # MODUL 3: Continue untuk skip data error
            
            temp = data['suhu']
            
            # MODUL 3: Conditional dalam loop
            if temp > hottest_temp:
                hottest_temp = temp
                hottest_city = data['kota']
            
            if temp < coldest_temp:
                coldest_temp = temp
                coldest_city = data['kota']
        
        return {
            'terpanas': {'kota': hottest_city, 'suhu': hottest_temp},
            'terdingin': {'kota': coldest_city, 'suhu': coldest_temp}
        }

# ==================== MODUL 4: FUNCTION DAN METHOD ====================
class WeatherCalculator:
    """MODUL 4: Demonstrasi function dan method"""
    
    @staticmethod
    def celsius_to_fahrenheit(celsius):
        """MODUL 4: Static method - konversi suhu"""
        return (celsius * 9/5) + 32
    
    @staticmethod
    def format_temperature(temp):
        """MODUL 4: Format suhu dengan koma untuk desimal"""
        return f"{temp:.1f}".replace('.', ',')
    
    def calculate_comfort_index(self, temperature, humidity):
        """MODUL 4: Method dengan parameter dan return value"""
        # MODUL 4: Perhitungan index kenyamanan sederhana
        if temperature < 20:
            return "Dingin", "low"
        elif temperature > 30 and humidity > 70:
            return "Panas Lembab", "high"
        elif 22 <= temperature <= 26 and 40 <= humidity <= 60:
            return "Sangat Nyaman", "ideal"
        else:
            return "Cukup Nyaman", "normal"
    
    def generate_weather_summary(self, cities_data):
        """MODUL 4: Complex method yang memanggil method lain"""
        summary = {
            'total_kota': len(cities_data),
            'kota_berhasil': 0,
            'kota_gagal': 0,
            'rekomendasi': []
        }
        
        # MODUL 4: Memanggil method dalam loop
        for data in cities_data:
            if data['success']:
                summary['kota_berhasil'] += 1
                # MODUL 4: Memanggil method lain
                comfort, level = self.calculate_comfort_index(
                    data['suhu'], data['kelembaban']
                )
                summary['rekomendasi'].append({
                    'kota': data['kota'],
                    'comfort': comfort,
                    'level': level
                })
            else:
                summary['kota_gagal'] += 1
        
        return summary

# ==================== MODUL 5: OOP PART 1 - CLASS, CONSTRUCTOR, INHERITANCE ====================
class BaseWeatherEntity:
    """MODUL 5: Base class (parent class)"""
    
    def __init__(self, name):
        # MODUL 5: Constructor dengan parameter
        self.name = name
        self.created_at = datetime.now()
        self.is_active = True
    
    def get_basic_info(self):
        """MODUL 5: Method dasar"""
        return f"Entitas: {self.name}"

class City(BaseWeatherEntity):
    """MODUL 5: Child class - Inheritance dari BaseWeatherEntity"""
    
    def __init__(self, name, country="ID"):
        # MODUL 5: Memanggil parent constructor
        super().__init__(name)
        self.country = country
        self.weather_data = None
        self.history = []
    
    def add_weather_data(self, temperature, humidity, condition):
        """MODUL 5: Method khusus child class"""
        self.weather_data = {
            'suhu': temperature,
            'kelembaban': humidity,
            'kondisi': condition,
            'waktu': datetime.now()
        }
        self.history.append(self.weather_data)
    
    def get_city_info(self):
        """MODUL 5: Override method dari parent"""
        base_info = super().get_basic_info()
        return f"{base_info} - Negara: {self.country}"

# ==================== MODUL 6: OOP PART 2 - POLYMORPHISM, ABSTRACTION, ENCAPSULATION ====================
class WeatherDataProvider(ABC):
    """MODUL 6: Abstract Base Class - Abstraction"""
    
    def __init__(self, api_key):
        self._api_key = api_key  # MODUL 6: Encapsulation (protected)
        self.__request_count = 0  # MODUL 6: Encapsulation (private)
    
    @abstractmethod
    def get_weather_data(self, city_name):
        """MODUL 6: Abstract method"""
        pass
    
    # MODUL 6: Getter dan Setter - Encapsulation
    def get_request_count(self):
        return self.__request_count
    
    def _increment_request_count(self):
        self.__request_count += 1

class RealWeatherProvider(WeatherDataProvider):
    """MODUL 6: Concrete class - implementasi abstract methods"""
    
    def __init__(self, api_key):
        super().__init__(api_key)
        self.base_url = "http://api.weatherapi.com/v1"
    
    def get_weather_data(self, city_name):
        """MODUL 6: Implementasi abstract method"""
        self._increment_request_count()
        
        try:
            url = f"{self.base_url}/current.json?key={self._api_key}&q={city_name}&aqi=no"
            print(f"🔍 Searching for: {city_name}")
            print(f"🌐 URL: {url}")
            
            response = requests.get(url, timeout=15)
            print(f"📡 Response Status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                current = data['current']
                location = data['location']
                
                print(f"✅ Found: {location['name']} - {current['condition']['text']}")
                
                return {
                    'success': True,
                    'kota': location['name'],
                    'suhu': current['temp_c'],
                    'suhu_f': current['temp_f'],
                    'kelembaban': current['humidity'],
                    'deskripsi': current['condition']['text'],
                    'icon_code': current['condition']['code'],
                    'angin': current['wind_kph'],
                    'tekanan': current['pressure_mb'],
                    'feels_like': current['feelslike_c'],
                    'feels_like_f': current['feelslike_f'],
                    'visibility': current['vis_km'],
                    'uv_index': current['uv'],
                    'timestamp': datetime.now().strftime("%H:%M")
                }
            else:
                error_data = response.json()
                error_msg = error_data['error']['message']
                print(f"❌ API Error: {error_msg}")
                return {
                    'success': False,
                    'error': f"{city_name}: {error_msg}"
                }
                
        except requests.exceptions.RequestException as e:
            error_msg = f"Koneksi error: {str(e)}"
            print(f"❌ {error_msg}")
            return {
                'success': False,
                'error': error_msg
            }
        except Exception as e:
            error_msg = f"Unexpected error: {str(e)}"
            print(f"❌ {error_msg}")
            return {
                'success': False,
                'error': error_msg
            }

# ==================== MODUL 7: STACK DAN QUEUE ====================
class WeatherHistoryStack:
    """MODUL 7: Implementasi Stack untuk history weather"""
    
    def __init__(self, max_size=5):
        self._items = []
        self.max_size = max_size
    
    def push(self, item):
        """MODUL 7: Tambah item ke stack"""
        if len(self._items) >= self.max_size:
            self._items.pop(0)
        self._items.append(item)
    
    def pop(self):
        """MODUL 7: Hapus dan return item terakhir"""
        if not self.is_empty():
            return self._items.pop()
        return None
    
    def is_empty(self):
        return len(self._items) == 0
    
    def get_all_items(self):
        return self._items.copy()

class WeatherDataQueue:
    """MODUL 7: Implementasi Queue untuk data weather"""
    
    def __init__(self):
        self._items = []
    
    def enqueue(self, item):
        """MODUL 7: Tambah item ke queue"""
        self._items.append(item)
    
    def dequeue(self):
        """MODUL 7: Hapus dan return item pertama"""
        if not self.is_empty():
            return self._items.pop(0)
        return None
    
    def is_empty(self):
        return len(self._items) == 0

# ==================== MODUL 8: GUI ====================
class WeatherPediaReal:
    def __init__(self, api_key):
        # MODUL 5: Constructor
        self.api_key = api_key
        
        # Database Manager
        self.db = DatabaseManager()
        
        # MODUL 6: Encapsulation - initialize providers
        self.weather_provider = RealWeatherProvider(api_key)
        
        # MODUL 7: Stack dan Queue
        self.history_stack = WeatherHistoryStack()
        self.data_queue = WeatherDataQueue()
        
        # MODUL 4: Utility classes
        self.processor = WeatherDataProcessor()
        self.calculator = WeatherCalculator()
        
        # MODUL 5: Data structures - Load cities from database
        self.cities = self.db.get_all_cities()
        if not self.cities:  # Jika database kosong, tambahkan kota default
            self.cities = ["Jakarta", "Bandung", "Surabaya", "Yogyakarta", "Denpasar"]
            for city in self.cities:
                self.db.add_city(city)
        
        self.city_objects = [City(city) for city in self.cities]  # MODUL 5: List of objects
        
        # MODUL 8: GUI Setup
        self.setup_gui()
        self.load_initial_data()
    
    def setup_gui(self):
        """MODUL 8: Setup GUI components"""
        self.window = tk.Tk()
        self.window.title("WeatherPedia - Real Weather Data")
        self.window.geometry("900x700")
        self.window.configure(bg='#f0f8ff')
        
        # MODUL 8: Notebook (Tab system)
        self.notebook = ttk.Notebook(self.window)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # MODUL 8: Create tabs untuk setiap modul
        self.setup_weather_tab()
        self.setup_statistics_tab()
        self.setup_history_tab()
        self.setup_manage_tab()
        
        # MODUL 8: Status bar
        self.status_var = tk.StringVar()
        self.status_var.set("Ready")
        status_bar = tk.Label(self.window, textvariable=self.status_var, 
                             relief='sunken', anchor='w', bg='#f0f8ff')
        status_bar.pack(fill='x', side='bottom')
    
    def setup_weather_tab(self):
        """MODUL 8: Tab untuk data cuaca real-time"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Data Cuaca")
        
        # Header
        header = tk.Label(tab, text="🌤️ WEATHERPEDIA - DATA CUACA REAL-TIME", 
                         font=("Arial", 16, "bold"), bg='#f0f8ff', fg='#2c3e50')
        header.pack(pady=15)
        
        # Status
        self.status_label = tk.Label(tab, text="🔄 Memuat data cuaca...", 
                                   font=("Arial", 10), bg='#f0f8ff', fg='#7f8c8d')
        self.status_label.pack()
        
        self.time_label = tk.Label(tab, text="🕐 Terakhir update: -", 
                                  font=("Arial", 9), bg='#f0f8ff', fg='#7f8c8d')
        self.time_label.pack()
        
        # Control buttons
        button_frame = tk.Frame(tab, bg='#f0f8ff')
        button_frame.pack(pady=10)
        
        refresh_btn = tk.Button(button_frame, text="🔄 Refresh Data", 
                               command=self.manual_refresh,
                               font=("Arial", 10), bg='#3498db', fg='white',
                               padx=15, pady=5)
        refresh_btn.pack(side="left", padx=5)
        
        # Loading indicator
        self.loading_label = tk.Label(tab, text="", 
                                     font=("Arial", 9), bg='#f0f8ff', fg='#e74c3c')
        self.loading_label.pack()
        
        # Weather display frame dengan scrollbar
        weather_container = tk.Frame(tab, bg='#f0f8ff')
        weather_container.pack(pady=20, fill="both", expand=True, padx=20)
        
        # Canvas dan Scrollbar
        canvas = tk.Canvas(weather_container, bg='#f0f8ff')
        scrollbar = ttk.Scrollbar(weather_container, orient="vertical", command=canvas.yview)
        self.weather_frame = tk.Frame(canvas, bg='#f0f8ff')
        
        self.weather_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.weather_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def setup_statistics_tab(self):
        """MODUL 8: Tab untuk statistik dan analisis"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Statistik")
        
        tk.Label(tab, text="📊 STATISTIK CUACA", 
                font=("Arial", 14, "bold"), bg='#f0f8ff').pack(pady=10)
        
        # Frame untuk kontrol statistik
        stats_control_frame = tk.Frame(tab, bg='#f0f8ff')
        stats_control_frame.pack(pady=5)
        
        tk.Label(stats_control_frame, text="Pilih Kota:", 
                font=("Arial", 10), bg='#f0f8ff').pack(side="left", padx=5)
        
        self.stats_city_var = tk.StringVar()
        self.stats_city_combo = ttk.Combobox(stats_control_frame, 
                                           textvariable=self.stats_city_var,
                                           state="readonly")
        self.stats_city_combo.pack(side="left", padx=5)
        
        btn_stats = tk.Button(stats_control_frame, text="Hitung Statistik", 
                             command=self.show_statistics,
                             font=("Arial", 10), bg='#3498db', fg='white',
                             padx=10, pady=5)
        btn_stats.pack(side="left", padx=5)
        
        btn_all_stats = tk.Button(stats_control_frame, text="Statistik Semua Kota", 
                                 command=self.show_all_statistics,
                                 font=("Arial", 10), bg='#27ae60', fg='white',
                                 padx=10, pady=5)
        btn_all_stats.pack(side="left", padx=5)
        
        self.stats_text = tk.Text(tab, height=20, width=80, font=("Arial", 10))
        self.stats_text.pack(pady=10, fill='both', expand=True, padx=10)
    
    def setup_history_tab(self):
        """MODUL 8: Tab untuk history data"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="History")
        
        tk.Label(tab, text="📜 HISTORY DATA CUACA", 
                font=("Arial", 14, "bold"), bg='#f0f8ff').pack(pady=10)
        
        # Frame untuk kontrol history
        history_control_frame = tk.Frame(tab, bg='#f0f8ff')
        history_control_frame.pack(pady=5)
        
        tk.Label(history_control_frame, text="Tampilkan:", 
                font=("Arial", 10), bg='#f0f8ff').pack(side="left", padx=5)
        
        self.history_type_var = tk.StringVar(value="weather")
        ttk.Radiobutton(history_control_frame, text="Data Cuaca", 
                       variable=self.history_type_var, value="weather").pack(side="left", padx=5)
        ttk.Radiobutton(history_control_frame, text="Permintaan", 
                       variable=self.history_type_var, value="requests").pack(side="left", padx=5)
        
        btn_history = tk.Button(history_control_frame, text="Refresh History", 
                               command=self.show_history,
                               font=("Arial", 10), bg='#3498db', fg='white',
                               padx=10, pady=5)
        btn_history.pack(side="left", padx=5)
        
        self.history_text = tk.Text(tab, height=20, width=80, font=("Arial", 9))
        self.history_text.pack(pady=10, fill='both', expand=True, padx=10)
    
    def setup_manage_tab(self):
        """Tab untuk mengelola kota"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Kelola Kota")
        
        tk.Label(tab, text="🏙️ KELOLA DAFTAR KOTA", 
                font=("Arial", 14, "bold"), bg='#f0f8ff').pack(pady=10)
        
        # Frame untuk tambah kota
        add_frame = tk.Frame(tab, bg='#f0f8ff')
        add_frame.pack(pady=10, fill="x", padx=20)
        
        tk.Label(add_frame, text="Tambah Kota Baru:", 
                font=("Arial", 11), bg='#f0f8ff').pack(anchor="w")
        
        add_subframe = tk.Frame(add_frame, bg='#f0f8ff')
        add_subframe.pack(fill="x", pady=5)
        
        self.new_city_entry = tk.Entry(add_subframe, font=("Arial", 12), width=20)
        self.new_city_entry.pack(side="left", padx=5)
        self.new_city_entry.bind('<Return>', lambda e: self.add_city())
        
        tk.Button(add_subframe, text="Tambah Kota", 
                 command=self.add_city,
                 font=("Arial", 10), bg='#27ae60', fg='white',
                 padx=10).pack(side="left", padx=5)
        
        # Daftar kota saat ini
        tk.Label(tab, text="Daftar Kota Saat Ini:", 
                font=("Arial", 11, "bold"), bg='#f0f8ff').pack(anchor="w", pady=(20,5), padx=20)
        
        # Frame untuk list kota dengan scrollbar
        list_frame = tk.Frame(tab, bg='#f0f8ff')
        list_frame.pack(fill="both", expand=True, padx=20, pady=5)
        
        self.cities_listbox = tk.Listbox(list_frame, font=("Arial", 11), height=8)
        self.cities_listbox.pack(side="left", fill="both", expand=True)
        
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.cities_listbox.yview)
        scrollbar.pack(side="right", fill="y")
        self.cities_listbox.configure(yscrollcommand=scrollbar.set)
        
        # Frame untuk tombol aksi
        action_frame = tk.Frame(tab, bg='#f0f8ff')
        action_frame.pack(pady=10)
        
        tk.Button(action_frame, text="Hapus Kota Terpilih", 
                 command=self.remove_selected_city,
                 font=("Arial", 10), bg='#e74c3c', fg='white',
                 padx=10).pack(side="left", padx=5)
        
        tk.Button(action_frame, text="Refresh Daftar", 
                 command=self.refresh_cities_list,
                 font=("Arial", 10), bg='#3498db', fg='white',
                 padx=10).pack(side="left", padx=5)
        
        # Isi listbox
        self.refresh_cities_list()

    def detect_special_conditions(self, weather_data):
        """MODUL 4: Deteksi kondisi khusus seperti pelangi"""
        conditions = []
        
        # Deteksi pelangi: biasanya setelah hujan + visibility baik + UV sedang
        if (any(word in weather_data['deskripsi'].lower() for word in ['rain', 'drizzle', 'shower']) and
            weather_data['visibility'] > 8 and
            weather_data['uv_index'] > 2 and
            weather_data['kelembaban'] > 60):
            conditions.append('🌈 Kemungkinan pelangi terlihat')
        
        # Deteksi cuaca cerah sempurna
        if (weather_data['suhu'] > 25 and 
            weather_data['kelembaban'] < 70 and
            weather_data['visibility'] > 10 and
            'sun' in weather_data['deskripsi'].lower()):
            conditions.append('☀️ Cuaca cerah sempurna')
        
        # Deteksi angin kencang
        if weather_data['angin'] > 20:
            conditions.append('💨 Angin kencang')
        
        # Deteksi UV ekstrem
        if weather_data['uv_index'] >= 8:
            conditions.append('⚠️ UV ekstrem - hati-hati!')
        elif weather_data['uv_index'] >= 6:
            conditions.append('☀️ UV tinggi - pakai sunscreen')
        
        return conditions
    
    def get_weather_icon(self, condition_code):
        """MODUL 4: Utility function"""
        icon_map = {
            # Clear
            1000: '☀️',  # Sunny
            # Cloudy
            1003: '⛅',  # Partly cloudy
            1006: '☁️',  # Cloudy
            1009: '☁️',  # Overcast
            # Rain
            1063: '🌦️',  # Patchy rain
            1180: '🌦️',  # Patchy rain
            1183: '🌧️',  # Light rain
            1186: '🌧️',  # Moderate rain
            1189: '🌧️',  # Heavy rain
            # Snow
            1114: '❄️',  # Blowing snow
            1210: '❄️',  # Patchy snow
            # Thunderstorm
            1087: '⛈️',  # Thundery outbreaks
            1273: '⛈️',  # Patchy light rain with thunder
        }
        return icon_map.get(condition_code, '🌈')
    
    def load_initial_data(self):
        """MODUL 8: Load data pertama kali"""
        self.loading_label.config(text="⏳ Mengambil data cuaca...")
        self.status_var.set("Memuat data cuaca...")
        thread = threading.Thread(target=self.update_weather_data)
        thread.daemon = True
        thread.start()
    
    def manual_refresh(self):
        """MODUL 8: Manual refresh data"""
        self.loading_label.config(text="⏳ Memperbarui data...")
        self.status_var.set("Memperbarui data...")
        thread = threading.Thread(target=self.update_weather_data)
        thread.daemon = True
        thread.start()
    
    def update_weather_data(self):
        """MODUL 3 & 5: Update data cuaca dengan perulangan dan OOP"""
        all_weather_data = []
        errors = []
        success_count = 0
        
        # MODUL 3: For loop melalui semua kota
        for city in self.cities:
            print(f"\n📡 Fetching weather for: {city}")
            
            # MODUL 6: Polymorphism - menggunakan provider
            weather = self.weather_provider.get_weather_data(city)
            
            if weather['success']:
                all_weather_data.append(weather)
                success_count += 1
                
                # Simpan ke database
                self.db.save_weather_data(weather)
                
                # MODUL 7: Add to queue untuk processing
                self.data_queue.enqueue({
                    'kota': city,
                    'data': weather,
                    'waktu': datetime.now()
                })
            else:
                all_weather_data.append(weather)
                errors.append(weather['error'])
        
        print(f"\n📊 Result: {success_count} success, {len(errors)} errors")
        
        # MODUL 7: Process queue
        processed_count = 0
        while not self.data_queue.is_empty():
            item = self.data_queue.dequeue()
            processed_count += 1
        
        # MODUL 7: Add to history stack
        self.history_stack.push({
            'timestamp': datetime.now(),
            'total_cities': len(self.cities),
            'processed': processed_count,
            'errors': len(errors)
        })
        
        # Simpan history permintaan ke database
        self.db.save_request_history(len(self.cities), success_count, len(errors))
        
        # MODUL 8: Update GUI di main thread
        self.window.after(0, self.update_display, all_weather_data, errors)
    
    def update_display(self, weather_data, errors):
        """MODUL 8: Update tampilan GUI"""
        # Clear previous data
        for widget in self.weather_frame.winfo_children():
            widget.destroy()
        
        # Update status
        if errors:
            self.status_label.config(text=f"❌ {len(errors)} error", fg='#e74c3c')
            for error in errors:
                error_label = tk.Label(self.weather_frame, text=f"⚠️ {error}", 
                                      font=("Arial", 9), bg='#f0f8ff', fg='#e74c3c')
                error_label.pack(pady=2)
        else:
            self.status_label.config(text="✅ Data berhasil dimuat", fg='#27ae60')
        
        success_count = sum(1 for data in weather_data if data['success'])
        
        self.time_label.config(text=f"🕐 Terakhir update: {datetime.now().strftime('%H:%M:%S')}")
        self.loading_label.config(text="")
        self.status_var.set(f"Data berhasil dimuat - {success_count} kota")
        
        # Update combo box untuk statistik
        self.stats_city_combo['values'] = self.cities
        
        # MODUL 3: Display weather data dengan loop
        for weather in weather_data:
            if weather['success']:
                # Frame utama untuk kota
                city_frame = tk.Frame(self.weather_frame, relief="ridge", bd=2, 
                                     bg='#ffffff', padx=15, pady=10)
                city_frame.pack(fill="x", pady=8, padx=5)  # padx dikurangi agar lebih lebar
                
                # Frame untuk header (kota + tombol hapus)
                header_frame = tk.Frame(city_frame, bg='#ffffff')
                header_frame.pack(fill="x", pady=(0, 5))
                
                # Informasi kota dan cuaca
                emoji_icon = self.get_weather_icon(weather['icon_code'])
                
                # Format suhu dengan koma
                temp_c_formatted = self.calculator.format_temperature(weather['suhu'])
                temp_f_formatted = self.calculator.format_temperature(weather['suhu_f'])
                feels_like_c = self.calculator.format_temperature(weather['feels_like'])
                feels_like_f = self.calculator.format_temperature(weather['feels_like_f'])
                
                # Main weather info - kiri
                main_info = f"{emoji_icon} {weather['kota']:15} {temp_c_formatted}°C ({temp_f_formatted}°F)"
                main_label = tk.Label(header_frame, text=main_info, 
                                     font=("Arial", 13, "bold"), bg='#ffffff', 
                                     fg='#2c3e50', justify="left")
                main_label.pack(side="left", anchor="w")
                
                # Tombol hapus - kanan
                delete_btn = tk.Button(header_frame, text="🗑️ Hapus", 
                                      command=lambda w=weather: self.remove_city_from_display(w['kota']),
                                      font=("Arial", 9), bg='#e74c3c', fg='white',
                                      padx=8, pady=2)
                delete_btn.pack(side="right", padx=5)
                
                # Description
                desc_label = tk.Label(city_frame, 
                                     text=f"   {weather['deskripsi']} • Terasa {feels_like_c}°C ({feels_like_f}°F)",
                                     font=("Arial", 10), bg='#ffffff', fg='#7f8c8d')
                desc_label.pack(anchor="w")
                
                # Details
                details_text = f"   💧 {weather['kelembaban']}% • 💨 {weather['angin']} km/h • 📊 {weather['tekanan']} hPa"
                details_text += f" • 👁️ {weather['visibility']} km • ☀️ UV {weather['uv_index']}"
                
                details_label = tk.Label(city_frame, text=details_text,
                                       font=("Arial", 9), bg='#ffffff', fg='#34495e')
                details_label.pack(anchor="w")
                
                # Deteksi kondisi khusus
                special_conditions = self.detect_special_conditions(weather)
                if special_conditions:
                    for condition in special_conditions:
                        condition_label = tk.Label(city_frame, text=f"   ⚡ {condition}",
                                                  font=("Arial", 9), bg='#ffffff', fg='#e67e22')
                        condition_label.pack(anchor="w")
                
                # Timestamp
                time_label = tk.Label(city_frame, text=f"   🕐 Update: {weather['timestamp']}",
                                    font=("Arial", 8), bg='#ffffff', fg='#95a5a6')
                time_label.pack(anchor="w")
    
    def remove_city_from_display(self, city_name):
        """Hapus kota langsung dari tampilan data cuaca"""
        if messagebox.askyesno("Konfirmasi", f"Hapus kota {city_name} dari daftar?"):
            # Hapus dari database
            self.db.remove_city(city_name)
            
            # Hapus dari list
            if city_name in self.cities:
                self.cities.remove(city_name)
            
            # Hapus dari city_objects
            self.city_objects = [city for city in self.city_objects if city.name != city_name]
            
            # Update status
            self.status_var.set(f"Kota {city_name} dihapus")
            
            # Refresh tampilan
            self.manual_refresh()
            
            # Refresh list di tab kelola kota (jika ada)
            if hasattr(self, 'cities_listbox'):
                self.refresh_cities_list()
            
            # Tampilkan notifikasi
            messagebox.showinfo("Sukses", f"Kota {city_name} telah dihapus!")
    
    def show_statistics(self):
        """MODUL 4: Menampilkan statistik untuk kota tertentu"""
        city_name = self.stats_city_var.get()
        if not city_name:
            messagebox.showwarning("Peringatan", "Pilih kota terlebih dahulu!")
            return
        
        # Ambil statistik dari database
        stats = self.db.get_city_statistics(city_name)
        
        if not stats or stats[3] == 0:  # data_count = 0
            self.stats_text.delete(1.0, tk.END)
            self.stats_text.insert(1.0, f"Tidak ada data history untuk kota {city_name}")
            return
        
        avg_temp_c, avg_temp_f, avg_humidity, data_count = stats
        
        output = f"=== STATISTIK CUACA {city_name.upper()} ===\n\n"
        output += f"📊 Periode: 7 hari terakhir\n"
        output += f"📈 Jumlah Data: {data_count} pencatatan\n\n"
        
        output += "📋 Rata-rata:\n"
        output += f"  🌡️ Suhu: {self.calculator.format_temperature(avg_temp_c)}°C ({self.calculator.format_temperature(avg_temp_f)}°F)\n"
        output += f"  💧 Kelembaban: {avg_humidity:.1f}%\n\n"
        
        # Ambil data terbaru untuk perbandingan
        recent_data = self.db.get_weather_history(city_name, 1)
        if recent_data:
            recent = recent_data[0]
            output += "📅 Data Terbaru:\n"
            output += f"  🌡️ Suhu: {self.calculator.format_temperature(recent[2])}°C ({self.calculator.format_temperature(recent[3])}°F)\n"
            output += f"  💧 Kelembaban: {recent[4]}%\n"
            output += f"  🌤️ Kondisi: {recent[5]}\n"
            output += f"  💨 Angin: {recent[6]} km/h\n"
            output += f"  📊 Tekanan: {recent[7]} hPa\n"
            output += f"  🕐 Waktu: {recent[8]}\n"
        
        self.stats_text.delete(1.0, tk.END)
        self.stats_text.insert(1.0, output)
    
    def show_all_statistics(self):
        """Menampilkan statistik untuk semua kota"""
        # Get current weather data dari provider
        sample_data = []
        for city in self.cities:
            weather = self.weather_provider.get_weather_data(city)
            if weather['success']:
                sample_data.append(weather)
        
        if not sample_data:
            self.stats_text.delete(1.0, tk.END)
            self.stats_text.insert(1.0, "Tidak ada data cuaca yang berhasil diambil.")
            return
        
        # MODUL 4: Menggunakan calculator
        stats = self.calculator.generate_weather_summary(sample_data)
        
        # MODUL 3: Menggunakan processor
        extremes = self.processor.find_extreme_conditions(sample_data)
        statistics = self.processor.calculate_statistics(sample_data)
        
        output = "=== STATISTIK SEMUA KOTA ===\n\n"
        output += f"📈 Total Kota: {stats['total_kota']}\n"
        output += f"✅ Berhasil: {stats['kota_berhasil']}\n"
        output += f"❌ Gagal: {stats['kota_gagal']}\n\n"
        
        output += "📊 Rata-rata:\n"
        output += f"  🌡️ Suhu: {self.calculator.format_temperature(statistics['rata_rata_suhu'])}°C\n"
        output += f"  💧 Kelembaban: {statistics['rata_rata_kelembaban']}%\n\n"
        
        output += "🔥❄️ Kondisi Ekstrem:\n"
        if extremes['terpanas']['kota']:
            output += f"  Terpanas: {extremes['terpanas']['kota']} ({self.calculator.format_temperature(extremes['terpanas']['suhu'])}°C)\n"
        if extremes['terdingin']['kota']:
            output += f"  Terdingin: {extremes['terdingin']['kota']} ({self.calculator.format_temperature(extremes['terdingin']['suhu'])}°C)\n\n"
        
        output += "👍 Rekomendasi:\n"
        for rec in stats['rekomendasi']:
            output += f"  🏙️ {rec['kota']}: {rec['comfort']}\n"
        
        # Tambahkan info Fahrenheit
        output += f"\n🌡️ Info Suhu Fahrenheit:\n"
        for data in sample_data:
            if data['success']:
                temp_f = self.calculator.format_temperature(data['suhu_f'])
                feels_f = self.calculator.format_temperature(data['feels_like_f'])
                output += f"  {data['kota']}: {temp_f}°F (terasa {feels_f}°F)\n"
        
        self.stats_text.delete(1.0, tk.END)
        self.stats_text.insert(1.0, output)
    
    def show_history(self):
        """MODUL 7: Menampilkan history dari database"""
        history_type = self.history_type_var.get()
        
        output = f"=== HISTORY {history_type.upper()} ===\n\n"
        
        if history_type == "weather":
            history_items = self.db.get_weather_history(limit=30)
            if not history_items:
                output += "Belum ada data cuaca tersimpan"
            else:
                output += f"{'Waktu':<20} {'Kota':<15} {'Suhu':<10} {'Kelembaban':<10} {'Kondisi':<15}\n"
                output += "-" * 70 + "\n"
                for item in history_items:
                    timestamp = item[8].split('.')[0]  # Remove microseconds
                    output += f"{timestamp:<20} {item[1]:<15} {item[2]:<10.1f} {item[4]:<10} {item[5]:<15}\n"
        
        else:  # requests
            history_items = self.db.get_request_history(limit=20)
            if not history_items:
                output += "Belum ada history permintaan"
            else:
                output += f"{'Waktu':<20} {'Total':<8} {'Berhasil':<8} {'Error':<8}\n"
                output += "-" * 50 + "\n"
                for item in history_items:
                    timestamp = item[4].split('.')[0]  # Remove microseconds
                    output += f"{timestamp:<20} {item[1]:<8} {item[2]:<8} {item[3]:<8}\n"
        
        output += f"\n📞 Total Request ke API: {self.weather_provider.get_request_count()}"
        
        self.history_text.delete(1.0, tk.END)
        self.history_text.insert(1.0, output)
    
    def add_city(self):
        """Tambah kota baru"""
        new_city = self.new_city_entry.get().strip()
        if not new_city:
            messagebox.showwarning("Peringatan", "Masukkan nama kota!")
            return
        
        # Test dulu apakah kota valid dengan API
        self.loading_label.config(text=f"⏳ Mengecek kota {new_city}...")
        self.status_var.set(f"Mengecek kota {new_city}...")
        
        def test_city():
            weather = self.weather_provider.get_weather_data(new_city)
            self.window.after(0, self.process_city_addition, new_city, weather)
        
        thread = threading.Thread(target=test_city)
        thread.daemon = True
        thread.start()
    
    def process_city_addition(self, new_city, weather):
        """Proses hasil penambahan kota"""
        if weather['success']:
            if self.db.add_city(new_city):
                self.cities.append(new_city)
                self.city_objects.append(City(new_city))
                self.new_city_entry.delete(0, tk.END)
                self.refresh_cities_list()
                self.loading_label.config(text="")
                self.status_var.set(f"Kota {new_city} berhasil ditambahkan!")
                messagebox.showinfo("Sukses", f"Kota {new_city} berhasil ditambahkan!")
                self.manual_refresh()  # Refresh data cuaca
            else:
                self.loading_label.config(text="")
                self.status_var.set("Kota sudah ada dalam daftar")
                messagebox.showwarning("Peringatan", f"Kota {new_city} sudah ada dalam daftar!")
        else:
            self.loading_label.config(text="")
            self.status_var.set("Gagal menambahkan kota")
            messagebox.showerror("Error", f"Gagal menambahkan kota {new_city}:\n{weather['error']}")
    
    def remove_selected_city(self):
        """Hapus kota yang dipilih"""
        selection = self.cities_listbox.curselection()
        if not selection:
            messagebox.showwarning("Peringatan", "Pilih kota yang akan dihapus!")
            return
        
        city_name = self.cities_listbox.get(selection[0])
        
        if messagebox.askyesno("Konfirmasi", f"Hapus kota {city_name} dari daftar?"):
            self.db.remove_city(city_name)
            self.cities.remove(city_name)
            self.refresh_cities_list()
            self.status_var.set(f"Kota {city_name} dihapus")
            self.manual_refresh()  # Refresh data cuaca
    
    def refresh_cities_list(self):
        """Refresh daftar kota di listbox"""
        self.cities_listbox.delete(0, tk.END)
        for city in sorted(self.cities):
            self.cities_listbox.insert(tk.END, city)
    
    def run(self):
        """MODUL 8: Start aplikasi"""
        self.window.mainloop()

# ==================== CONFIGURATION ====================
API_KEY = "b2c562bfcc16473b955133803252211"

# ==================== RUN APPLICATION ====================
if __name__ == "__main__":
    print("🚀 Starting WeatherPedia with Database Support...")
    print("🔑 API Key:", API_KEY)
    print("🌐 Connecting to WeatherAPI...")
    print("💾 Database: weatherpedia.db")
    
    app = WeatherPediaReal(API_KEY)
    app.run()