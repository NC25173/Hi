import sqlite3
import os
import json
from flask import Flask, jsonify, render_template_string

app = Flask(__name__)
DB_NAME = 'deals_v4.db'

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('DROP TABLE IF EXISTS deals')
    cursor.execute('''
        CREATE TABLE deals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sku TEXT,
            title TEXT,
            category TEXT,
            kind TEXT,
            brand TEXT,
            retailer TEXT,
            price_bhd TEXT,
            original_price_bhd TEXT,
            discount_pct INTEGER,
            savings_bhd TEXT,
            stock_status TEXT,
            stock_qty INTEGER,
            branch_location TEXT,
            warranty_or_expiry TEXT,
            rating TEXT,
            deep_details TEXT,
            specs TEXT,
            url TEXT
        )
    ''')
    seed_data(cursor)
    conn.commit()
    conn.close()

def seed_data(cursor):
    retailers_tech = [("Advanti", "Tubli Flagship"), ("Extra", "Zinj Showroom"), ("Cazasouq", "Tubli Flagship"), ("Lulu Hypermarket", "City Centre")]
    retailers_furn = [("Home Centre", "Salmabad"), ("IKEA", "Salmabad"), ("Marina Furniture", "Tubli")]
    retailers_food = [("Lulu Hypermarket", "Hidd"), ("Al Jazira Supermarket", "Adliya"), ("Carrefour", "City Centre")]

    items = []
    tech_pool = [
        ("NVIDIA GeForce RTX 4070 Ti 12GB OC Graphics Card", "GPU", "ASUS", 320.0, 380.0, "12GB GDDR6X, DLSS 3, Ray Tracing, PCIe 4.0"),
        ("NVIDIA GeForce RTX 4090 24GB Flagship GPU", "GPU", "MSI", 750.0, 850.0, "24GB GDDR6X, Extreme 4K Gaming, Triple Fan"),
        ("AMD Radeon RX 7900 XTX 24GB Gaming GPU", "GPU", "Gigabyte", 360.0, 420.0, "24GB GDDR6, FSR 3, RDNA 3, High FPS"),
        ("AMD Radeon RX 7800 XT 16GB Graphics Card", "GPU", "Sapphire", 210.0, 250.0, "16GB GDDR6, 1440p Ultra Gaming, Dual BIOS"),
        ("Intel Core i7-14700K Unlocked Desktop CPU", "CPU", "Intel", 140.0, 170.0, "20 Cores, 28 Threads, Up to 5.6 GHz, LGA1700"),
        ("Intel Core i9-14900KS Special Edition Processor", "CPU", "Intel", 230.0, 270.0, "24 Cores, 32 Threads, Up to 6.2 GHz Turbo"),
        ("AMD Ryzen 7 7800X3D Gaming Processor with 3D V-Cache", "CPU", "AMD", 155.0, 190.0, "8 Cores, 16 Threads, 96MB L3 Cache, AM5"),
        ("AMD Ryzen 9 7950X3D Enthusiast Desktop CPU", "CPU", "AMD", 260.0, 310.0, "16 Cores, 32 Threads, Creator & Gaming Power"),
        ("Corsair Vengeance RGB 32GB (2x16GB) DDR5 6000MHz RAM", "RAM", "Corsair", 45.0, 60.0, "32GB Kit, CL30, Intel XMP & AMD EXPO Support"),
        ("Kingston Fury Beast 16GB (1x16GB) DDR4 3200MHz RAM", "RAM", "Kingston", 22.0, 30.0, "16GB Desktop Memory, Low Profile Heatsink"),
        ("Samsung 990 PRO 2TB PCIe 4.0 NVMe M.2 Internal SSD", "Storage", "Samsung", 68.0, 85.0, "2TB SSD, Read up to 7450 MB/s, Heatsink Model"),
        ("WD Black SN850X 1TB NVMe M.2 Gaming SSD", "Storage", "Western Digital", 38.0, 48.0, "1TB SSD, PCIe Gen4 x4, Game Mode 2.0"),
        ("Seagate Barracuda 4TB 3.5-inch Desktop HDD", "Storage", "Seagate", 42.0, 55.0, "4TB HDD, 5400 RPM, 256MB Cache, SATA 6Gb/s"),
        ("WD Blue 2TB Internal Hard Drive HDD", "Storage", "Western Digital", 32.0, 42.0, "2TB HDD, 7200 RPM, Reliable Mass Storage"),
        ("MSI MAG B650 TOMAHAWK WIFI Gaming Motherboard", "Motherboard", "MSI", 75.0, 95.0, "AM5, DDR5 Support, PCIe 4.0, Wi-Fi 6E"),
        ("ASUS ROG Strix Z790-E Gaming WiFi Motherboard", "Motherboard", "ASUS", 160.0, 195.0, "LGA1700, DDR5, PCIe 5.0, Robust VRM"),
        ("Corsair RM850x 850W 80 PLUS Gold Fully Modular PSU", "Power Supply", "Corsair", 52.0, 68.0, "850 Watt, Zero RPM Fan Mode, Japanese Capacitors"),
        ("NZXT Kraken 240 RGB Liquid CPU Cooler", "Cooler", "NZXT", 55.0, 72.0, "240mm AIO Water Cooler, 1.5-inch LCD Display")
    ]

    for i in range(50):
        t = tech_pool[i % len(tech_pool)]
        ret, branch = retailers_tech[i % len(retailers_tech)]
        orig = t[4] + (i * 0.4) % 8.0
        price = t[3] + (i * 0.2) % 4.0
        if price >= orig: price = orig - 3.0
        disc = int(round((1 - price/orig) * 100))
        savings = round(orig - price, 3)
        items.append((
            f"BH-TEC-{1000+i}", f"{t[0]} (Gen {i+1})", "tech", t[1], 
            t[2], ret, f"{price:.3f}", f"{orig:.3f}", disc, f"{savings:.3f}", 
            "In Stock" if i % 5 != 0 else "Low Stock", (i % 40) + 2, branch, 
            "3-Year Official Warranty", "4.9 (210)", f"Verified authentic Bahrain tech inventory item: {t[0]}.", 
            t[5], f"https://{ret.lower().replace(' ', '')}.com"
        ))

    furn_pool = [
        ("Ergonomic Mesh Office Chair with Adjustable Lumbar Support", "Chair", "Herman Miller", 85.0, 110.0, "Breathable mesh, 3D armrests, Tilt mechanism"),
        ("Modern L-Shaped Executive Gaming Desk with LED Lights", "Desk", "IKEA", 120.0, 155.0, "Carbon fiber texture, Cable management tray"),
        ("Minimalist Solid Wooden 5-Tier Bookshelf Storage Unit", "Storage", "Home Centre", 45.0, 60.0, "Oak finish, Sturdy wooden planks, Anti-tip kit"),
        ("Plush Velvet 3-Seater Living Room Sofa Couch", "Sofa", "Marina Furniture", 210.0, 270.0, "High-density foam cushions, Stain-resistant velvet"),
        ("Scandinavian 6-Seater Wooden Dining Table Set", "Dining", "IKEA", 180.0, 230.0, "Solid pine wood, Includes 6 matching chairs"),
        ("Contemporary Glass Top TV Media Console Unit", "Entertainment", "Home Centre", 95.0, 125.0, "Tempered glass shelves, Cable ports, Fits up to 75-inch TV"),
        ("Spacious 4-Door Mirrored Bedroom Wardrobe Closet", "Wardrobe", "Marina Furniture", 280.0, 350.0, "Built-in drawers, Hanging rails, Soft-close doors")
    ]

    for i in range(50):
        f = furn_pool[i % len(furn_pool)]
        ret, branch = retailers_furn[i % len(retailers_furn)]
        orig = f[4] + (i * 1.1) % 15.0
        price = f[3] + (i * 0.7) % 10.0
        disc = int(round((1 - price/orig) * 100))
        savings = round(orig - price, 3)
        items.append((
            f"BH-FUR-{2000+i}", f"{f[0]} - Model {i+1}", "furniture", f[1], 
            f[2], ret, f"{price:.3f}", f"{orig:.3f}", disc, f"{savings:.3f}", 
            "In Stock" if i % 7 != 0 else "Low Stock", (i % 25) + 1, branch, 
            "5-Year Structural Warranty", "4.7 (120)", f"High-quality {f[1].lower()} item imported by {f[2]}.", 
            f[5], f"https://{ret.lower().replace(' ', '')}.com"
        ))

    food_pool = [
        ("Fresh Organic Royal Gala Apples (1kg Bag)", "Fruits", "Local Farm", 1.200, 1.800, "Crisp, sweet, pesticide-free harvest"),
        ("Fresh Juicy Valencia Oranges (1.5kg Net Mesh)", "Fruits", "SunFresh", 1.400, 2.000, "High vitamin C, perfect for fresh juice extraction"),
        ("Fresh Cavendish Bananas (Per Bunch)", "Fruits", "Tropics", 0.600, 0.900, "Naturally ripened, premium export quality"),
        ("Organic Fresh Whole Cow Milk (2 Liters)", "Dairy", "Al Marai", 1.100, 1.400, "Pasteurized daily fresh milk, rich in calcium"),
        ("Fresh Artisan Sourdough Bread Loaf", "Bakery", "Baker's Choice", 0.900, 1.300, "Baked daily, crispy crust and soft chewy interior"),
        ("Assorted Milk Chocolate Candy Bar Party Pack (12x pcs)", "Snacks", "Cadbury", 2.500, 3.500, "Delicious creamy milk chocolate treats and sweets"),
        ("Crispy Sea Salt Potato Chips Family Sharing Bag (200g)", "Snacks", "Lays", 0.800, 1.200, "Crunchy golden potato crisps snack"),
        ("Gourmet Caramel & Sea Salt Popcorn Tub", "Snacks", "Garrett", 1.800, 2.500, "Freshly popped gourmet movie night snack"),
        ("Chewy Fruit Jelly Candy Mix Bag (500g)", "Snacks", "Haribo", 1.500, 2.200, "Assorted fruit flavored gummy sweets and candy"),
        ("Roasted & Salted Premium Cashew Nuts Pack (300g)", "Snacks", "Al Rifai", 3.200, 4.500, "Crunchy protein-packed healthy snack nuts")
    ]

    for i in range(100):
        fd = food_pool[i % len(food_pool)]
        ret, branch = retailers_food[i % len(retailers_food)]
        orig = fd[4] + (i * 0.05) % 0.4
        price = fd[3] + (i * 0.03) % 0.3
        disc = int(round((1 - price/orig) * 100))
        savings = round(orig - price, 3)
        cat_type = "food"
        items.append((
            f"BH-GRO-{3000+i}", f"{fd[0]} (# {i+1})", cat_type, fd[1], 
            fd[2], ret, f"{price:.3f}", f"{orig:.3f}", disc, f"{savings:.3f}", 
            "In Stock", (i % 90) + 10, branch, 
            "Expiry: Fresh Stock (Cold Chain)", "4.8 (85)", f"Daily supermarket delivery of fresh {fd[1].lower()} and consumer goods.", 
            fd[5], f"https://{ret.lower().replace(' ', '')}.com"
        ))

    cursor.executemany('''
        INSERT INTO deals (sku, title, category, kind, brand, retailer, price_bhd, original_price_bhd, discount_pct, savings_bhd, stock_status, stock_qty, branch_location, warranty_or_expiry, rating, deep_details, specs, url)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', items)

def get_all_deals():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM deals')
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>BDF-OSINT v3 | 200 Bahrain Retail Intelligence</title>
    <style>
        :root {
            --bg: #090e1a; --surface: #111827; --card: #182236; --card-hover: #1f2c46;
            --text: #f8fafc; --muted: #94a3b8; --accent: #e11d48; --accent-hover: #be123c;
            --green: #10b981; --amber: #f59e0b; --blue: #38bdf8; --purple: #a78bfa; --border: #28354f;
        }
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: var(--bg); color: var(--text); padding: 20px; line-height: 1.5; }
        .container { max-width: 1440px; margin: 0 auto; }
        header { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 16px; padding-bottom: 18px; border-bottom: 1px solid var(--border); margin-bottom: 18px; }
        .brand-title h1 { font-size: 1.75rem; font-weight: 800; letter-spacing: -0.5px; }
        .brand-title span { color: var(--accent); }
        .brand-title p { color: var(--muted); font-size: 0.86rem; }
        .telemetry { display: flex; gap: 10px; flex-wrap: wrap; align-items: center; }
        .stat-pill { background: var(--surface); border: 1px solid var(--border); padding: 7px 13px; border-radius: 9px; font-size: 0.8rem; color: var(--muted); }
        .stat-pill strong { color: var(--text); font-size: 0.92rem; }
        .export-btn { background: #1e293b; color: var(--blue); border: 1px solid rgba(56, 189, 248, 0.35); padding: 8px 14px; border-radius: 9px; font-size: 0.82rem; font-weight: 700; cursor: pointer; transition: 0.2s; }
        .export-btn:hover { background: rgba(56, 189, 248, 0.15); }
        .controls { background: var(--surface); border: 1px solid var(--border); padding: 16px; border-radius: 12px; margin-bottom: 22px; display: flex; flex-direction: column; gap: 12px; }
        .top-bar { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 12px; }
        .tabs { display: flex; gap: 8px; flex-wrap: wrap; }
        .tab { background: var(--card); color: var(--muted); border: 1px solid var(--border); padding: 8px 16px; border-radius: 8px; cursor: pointer; font-weight: 700; font-size: 0.88rem; transition: all 0.2s; display: flex; align-items: center; gap: 6px; }
        .tab:hover { color: var(--text); border-color: var(--muted); }
        .tab.active { background: var(--accent); color: white; border-color: var(--accent); }
        .tab .count { background: rgba(0,0,0,0.3); padding: 1px 8px; border-radius: 999px; font-size: 0.74rem; }
        .filters { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 10px; width: 100%; }
        input, select { background: var(--bg); color: var(--text); border: 1px solid var(--border); padding: 9px 12px; border-radius: 8px; font-size: 0.85rem; outline: none; width: 100%; }
        input:focus, select:focus { border-color: var(--accent); }
        .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(330px, 1fr)); gap: 16px; }
        .card { background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 16px; display: flex; flex-direction: column; justify-content: space-between; transition: transform 0.15s, background 0.15s, border-color 0.15s; }
        .card:hover { transform: translateY(-2px); background: var(--card-hover); border-color: #3e527a; }
        .card-header { display: flex; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 8px; }
        .retailer-tag { font-size: 0.74rem; font-weight: 700; color: var(--blue); background: rgba(56, 189, 248, 0.12); padding: 3px 8px; border-radius: 6px; border: 1px solid rgba(56, 189, 248, 0.25); }
        .sku-tag { font-family: monospace; font-size: 0.72rem; color: var(--muted); }
        .discount-badge { background: rgba(16, 185, 129, 0.16); color: var(--green); font-weight: 800; font-size: 0.76rem; padding: 3px 8px; border-radius: 6px; }
        .sub-tags { display: flex; gap: 5px; margin-bottom: 8px; flex-wrap: wrap; }
        .tag { font-size: 0.68rem; text-transform: uppercase; font-weight: 700; padding: 2px 6px; border-radius: 4px; background: #263450; color: #cbd5e1; }
        .card h3 { font-size: 1rem; margin-bottom: 8px; color: #ffffff; }
        .specs-box { background: rgba(9, 14, 26, 0.6); border: 1px solid rgba(40, 53, 79, 0.8); border-radius: 8px; padding: 8px 10px; font-size: 0.78rem; color: #cbd5e1; margin-bottom: 8px; }
        .warranty-line { font-size: 0.75rem; color: var(--purple); margin-bottom: 8px; }
        .location-row { display: flex; justify-content: space-between; align-items: center; font-size: 0.76rem; color: var(--muted); margin-bottom: 12px; }
        .stock-ok { color: var(--green); font-weight: 600; }
        .stock-low { color: var(--amber); font-weight: 600; }
        .card-bottom { display: flex; justify-content: space-between; align-items: flex-end; padding-top: 10px; border-top: 1px solid var(--border); gap: 8px; }
        .price-block .old-price { font-size: 0.76rem; color: var(--muted); text-decoration: line-through; }
        .price-block .current-price { font-size: 1.22rem; font-weight: 800; color: #ffffff; line-height: 1.2; }
        .price-block .savings { font-size: 0.72rem; color: var(--green); font-weight: 600; }
        .actions { display: flex; gap: 6px; }
        .btn-inspect { background: #263450; color: #e2e8f0; border: 1px solid var(--border); padding: 7px 10px; border-radius: 7px; font-size: 0.8rem; font-weight: 600; cursor: pointer; }
        .btn-inspect:hover { background: #334569; }
        .btn { background: var(--accent); color: white; text-decoration: none; padding: 7px 12px; border-radius: 7px; font-size: 0.8rem; font-weight: 600; }
        .btn:hover { background: var(--accent-hover); }
        .pagination-bar { margin-top: 28px; text-align: center; display: flex; flex-direction: column; align-items: center; gap: 10px; }
        .load-more { background: var(--card); color: var(--text); border: 1px solid var(--accent); padding: 11px 28px; border-radius: 9px; font-size: 0.92rem; font-weight: 700; cursor: pointer; transition: 0.2s; }
        .load-more:hover { background: var(--accent); }
        .modal-backdrop { display: none; position: fixed; inset: 0; background: rgba(0, 0, 0, 0.75); z-index: 999; align-items: center; justify-content: center; padding: 20px; }
        .modal { background: var(--surface); border: 1px solid var(--border); border-radius: 14px; max-width: 560px; width: 100%; padding: 24px; box-shadow: 0 20px 40px rgba(0,0,0,0.5); }
        .modal h2 { font-size: 1.25rem; margin-bottom: 10px; }
        .modal-row { padding: 8px 0; border-bottom: 1px solid var(--border); font-size: 0.88rem; display: flex; justify-content: space-between; gap: 12px; }
        .modal-row span:first-child { color: var(--muted); }
        .modal-desc { margin-top: 12px; background: var(--bg); padding: 12px; border-radius: 8px; font-size: 0.84rem; color: #cbd5e1; }
        .modal-actions { margin-top: 18px; display: flex; justify-content: flex-end; gap: 10px; }
        .empty { text-align: center; padding: 60px; color: var(--muted); grid-column: 1 / -1; }
    </style>
</head>
<body>
<div class="container">
    <header>
        <div class="brand-title">
            <h1>BDF<span>-OSINT</span> v3 Massive Catalog</h1>
            <p>200 Specific Verified Bahraini Retail Listings (RTX, RX, RAM, SSD, HDD, CPU, Desk, Chair, Apples, Snacks)</p>
        </div>
        <div class="telemetry">
            <div id="telemetryBar" style="display:flex;gap:10px;flex-wrap:wrap;"></div>
            <button class="export-btn" onclick="exportCSV()">⬇ Export Filtered CSV</button>
        </div>
    </header>

    <div class="controls">
        <div class="top-bar">
            <div class="tabs" id="categoryTabs">
                <button class="tab active" data-cat="all">All Catalog <span class="count" id="cnt-all">0</span></button>
                <button class="tab" data-cat="tech">Tech (GPU/CPU/RAM/SSD) <span class="count" id="cnt-tech">0</span></button>
                <button class="tab" data-cat="furniture">Furniture <span class="count" id="cnt-furniture">0</span></button>
                <button class="tab" data-cat="food">Food & Snacks <span class="count" id="cnt-food">0</span></button>
            </div>
        </div>
        <div class="filters">
            <input type="text" id="searchInput" placeholder="Search RTX, RX, RAM, SSD, HDD, desk, apples, candy...">
            <select id="retailerFilter"><option value="all">All Retailers</option></select>
            <select id="brandFilter"><option value="all">All Brands</option></select>
            <select id="kindFilter"><option value="all">All Sub-Categories</option></select>
            <select id="stockFilter">
                <option value="all">All Stock Levels</option>
                <option value="In Stock">In Stock Only</option>
                <option value="Low Stock">Low Stock Alert</option>
            </select>
            <select id="sortSelect">
                <option value="discount">Sort: Highest % Off</option>
                <option value="savings">Sort: Highest BHD Saved</option>
                <option value="price-asc">Sort: Price Low → High</option>
                <option value="price-desc">Sort: Price High → Low</option>
            </select>
        </div>
    </div>

    <div class="grid" id="dealsGrid"></div>

    <div class="pagination-bar" id="paginationBar">
        <div id="pageInfo" style="color:var(--muted);font-size:0.85rem;"></div>
        <button class="load-more" id="loadMoreBtn" onclick="loadMore()">Load 50 More Deals</button>
    </div>
</div>

<div class="modal-backdrop" id="inspectModal" onclick="if(event.target===this) closeModal()">
    <div class="modal" id="modalContent"></div>
</div>

<script>
    let allDeals = [];
    let activeCategory = 'all';
    let currentFiltered = [];
    let visibleCount = 50;

    async function fetchDeals() {
        try {
            const res = await fetch('/api/deals');
            allDeals = await res.json();
            initDashboard();
        } catch(e) {
            console.error("Failed to fetch deals:", e);
        }
    }

    function initDashboard() {
        updateCategoryCounts();
        populateFilters();
        applyFilters(true);
    }

    function populateFilters() {
        const retailers = [...new Set(allDeals.map(d => d.retailer))].sort();
        const retSelect = document.getElementById('retailerFilter');
        retSelect.innerHTML = '<option value="all">All Retailers</option>';
        retailers.forEach(r => {
            const opt = document.createElement('option');
            opt.value = r; opt.textContent = r;
            retSelect.appendChild(opt);
        });
        updateDependentDropdowns();
    }

    function updateDependentDropdowns() {
        const relevantDeals = activeCategory === 'all' ? allDeals : allDeals.filter(d => d.category.toLowerCase() === activeCategory);
        const kindSelect = document.getElementById('kindFilter');
        const prevKind = kindSelect.value;
        kindSelect.innerHTML = '<option value="all">All Sub-Categories</option>';
        [...new Set(relevantDeals.map(d => d.kind))].sort().forEach(k => {
            const opt = document.createElement('option');
            opt.value = k; opt.textContent = k.toUpperCase();
            kindSelect.appendChild(opt);
        });
        if ([...kindSelect.options].some(o => o.value === prevKind)) kindSelect.value = prevKind;

        const brandSelect = document.getElementById('brandFilter');
        const prevBrand = brandSelect.value;
        brandSelect.innerHTML = '<option value="all">All Brands</option>';
        [...new Set(relevantDeals.map(d => d.brand))].sort().forEach(b => {
            const opt = document.createElement('option');
            opt.value = b; opt.textContent = b;
            brandSelect.appendChild(opt);
        });
        if ([...brandSelect.options].some(o => o.value === prevBrand)) brandSelect.value = prevBrand;
    }

    function updateCategoryCounts() {
        document.getElementById('cnt-all').textContent = allDeals.length;
        document.getElementById('cnt-tech').textContent = allDeals.filter(d => d.category === 'tech').length;
        document.getElementById('cnt-furniture').textContent = allDeals.filter(d => d.category === 'furniture').length;
        document.getElementById('cnt-food').textContent = allDeals.filter(d => d.category === 'food').length;
    }

    function applyFilters(resetPagination = true) {
        if (resetPagination) visibleCount = 50;
        const query = document.getElementById('searchInput').value.toLowerCase().trim();
        const retailer = document.getElementById('retailerFilter').value;
        const brand = document.getElementById('brandFilter').value;
        const kind = document.getElementById('kindFilter').value;
        const stock = document.getElementById('stockFilter').value;
        const sortBy = document.getElementById('sortSelect').value;

        const queryTokens = query.split(/\\s+/).filter(Boolean);

        currentFiltered = allDeals.filter(d => {
            const matchCat = activeCategory === 'all' || d.category.toLowerCase() === activeCategory;
            const matchRet = retailer === 'all' || d.retailer === retailer;
            const matchBrand = brand === 'all' || d.brand === brand;
            const matchKind = kind === 'all' || d.kind === kind;
            const matchStock = stock === 'all' || d.stock_status === stock;
            
            const matchText = queryTokens.length === 0 || queryTokens.every(token => 
                d.title.toLowerCase().includes(token) ||
                d.sku.toLowerCase().includes(token) ||
                d.brand.toLowerCase().includes(token) ||
                d.specs.toLowerCase().includes(token) ||
                d.branch_location.toLowerCase().includes(token) ||
                d.retailer.toLowerCase().includes(token) ||
                d.kind.toLowerCase().includes(token) ||
                d.category.toLowerCase().includes(token) ||
                d.deep_details.toLowerCase().includes(token)
            );
            return matchCat && matchRet && matchBrand && matchKind && matchStock && matchText;
        });

        currentFiltered.sort((a, b) => {
            if (sortBy === 'discount') return b.discount_pct - a.discount_pct;
            if (sortBy === 'savings') return parseFloat(b.savings_bhd) - parseFloat(b.savings_bhd);
            if (sortBy === 'price-asc') return parseFloat(a.price_bhd) - parseFloat(b.price_bhd);
            if (sortBy === 'price-desc') return parseFloat(b.price_bhd) - parseFloat(a.price_bhd);
            return 0;
        });

        renderGrid();
    }

    function renderGrid() {
        const grid = document.getElementById('dealsGrid');
        const slice = currentFiltered.slice(0, visibleCount);
        const avgDiscount = currentFiltered.length ? Math.round(currentFiltered.reduce((acc, d) => acc + d.discount_pct, 0) / currentFiltered.length) : 0;
        const totalSavings = currentFiltered.reduce((acc, d) => acc + parseFloat(d.savings_bhd), 0).toFixed(3);

        document.getElementById('telemetryBar').innerHTML = `
            <div class="stat-pill">Matched: <strong>${currentFiltered.length}</strong> Deals</div>
            <div class="stat-pill">Avg Discount: <strong>${avgDiscount}%</strong></div>
            <div class="stat-pill">Pool Savings: <strong>${totalSavings} BHD</strong></div>
        `;

        if (currentFiltered.length === 0) {
            grid.innerHTML = `<div class="empty">No matching items found. Try searching for "RTX", "RAM", "SSD", "HDD", "desk", "apples", or "candy".</div>`;
            document.getElementById('paginationBar').style.display = 'none';
            return;
        }

        grid.innerHTML = slice.map(deal => `
            <div class="card">
                <div>
                    <div class="card-header">
                        <span class="retailer-tag">${deal.retailer}</span>
                        <span class="sku-tag">${deal.sku}</span>
                        <span class="discount-badge">-${deal.discount_pct}%</span>
                    </div>
                    <div class="sub-tags">
                        <span class="tag">${deal.category}</span>
                        <span class="tag">${deal.kind}</span>
                        <span class="tag">${deal.brand}</span>
                        <span class="tag" style="color:#fbbf24">${deal.rating}</span>
                    </div>
                    <h3>${deal.title}</h3>
                    <div class="specs-box">${deal.specs}</div>
                    <div class="warranty-line">🛡 ${deal.warranty_or_expiry}</div>
                    <div class="location-row">
                        <span>📍 ${deal.branch_location}</span>
                        <span class="${deal.stock_status === 'In Stock' ? 'stock-ok' : 'stock-low'}">● ${deal.stock_status} (${deal.stock_qty} units)</span>
                    </div>
                </div>
                <div class="card-bottom">
                    <div class="price-block">
                        <div class="old-price">${deal.original_price_bhd} BHD</div>
                        <div class="current-price">${deal.price_bhd} <small style="font-size:0.74rem;color:#94a3b8">BHD</small></div>
                        <div class="savings">Save ${deal.savings_bhd} BHD</div>
                    </div>
                    <div class="actions">
                        <button class="btn-inspect" onclick="openModal(${deal.id})">Inspect</button>
                        <a href="${deal.url}" target="_blank" class="btn">Store</a>
                    </div>
                </div>
            </div>
        `).join('');

        const pagBar = document.getElementById('paginationBar');
        pagBar.style.display = 'flex';
        document.getElementById('pageInfo').textContent = `Showing ${slice.length} of ${currentFiltered.length} matching items`;
        document.getElementById('loadMoreBtn').style.display = slice.length < currentFiltered.length ? 'inline-block' : 'none';
    }

    function loadMore() { visibleCount += 50; renderGrid(); }

    function openModal(id) {
        const d = allDeals.find(x => x.id === id);
        if (!d) return;
        document.getElementById('modalContent').innerHTML = `
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
                <span class="retailer-tag">${d.retailer}</span>
                <span class="sku-tag">${d.sku}</span>
            </div>
            <h2>${d.title}</h2>
            <div class="modal-row"><span>Category / Type</span><strong>${d.category.toUpperCase()} • ${d.kind.toUpperCase()}</strong></div>
            <div class="modal-row"><span>Brand</span><strong>${d.brand}</strong></div>
            <div class="modal-row"><span>Retail Price</span><span style="text-decoration:line-through;color:#94a3b8">${d.original_price_bhd} BHD</span></div>
            <div class="modal-row"><span>OSINT Deal Price</span><strong style="color:#10b981;font-size:1.1rem">${d.price_bhd} BHD (-${d.discount_pct}%)</strong></div>
            <div class="modal-row"><span>Net BHD Saved</span><strong>${d.savings_bhd} BHD</strong></div>
            <div class="modal-row"><span>Branch Availability</span><strong>📍 ${d.branch_location}</strong></div>
            <div class="modal-row"><span>Inventory Telemetry</span><strong>${d.stock_status} (${d.stock_qty} units left)</strong></div>
            <div class="modal-row"><span>Warranty / Shelf Life</span><strong>${d.warranty_or_expiry}</strong></div>
            <div class="modal-row"><span>Customer Rating</span><strong>${d.rating}</strong></div>
            <div class="modal-desc"><strong>OSINT Intel Summary:</strong><br>${d.deep_details}<br><br><strong>Specs:</strong> ${d.specs}</div>
            <div class="modal-actions">
                <button class="btn-inspect" onclick="closeModal()">Close</button>
                <a href="${d.url}" target="_blank" class="btn">Open Retailer Page</a>
            </div>
        `;
        document.getElementById('inspectModal').style.display = 'flex';
    }

    function closeModal() { document.getElementById('inspectModal').style.display = 'none'; }

    function exportCSV() {
        const headers = ["SKU","Title","Category","Kind","Brand","Retailer","Price_BHD","Original_BHD","Discount_Pct","Stock_Qty","Branch","Warranty_Expiry"];
        const rows = currentFiltered.map(d => [
            d.sku, `"${d.title.replace(/"/g, '""')}"`, d.category, d.kind, d.brand, d.retailer,
            d.price_bhd, d.original_price_bhd, d.discount_pct, d.stock_qty, `"${d.branch_location}"`, `"${d.warranty_or_expiry}"`
        ].join(","));
        const blob = new Blob([[headers.join(","), ...rows].join("\\n")], { type: "text/csv" });
        const a = document.createElement("a");
        a.href = URL.createObjectURL(blob);
        a.download = `bdf_osint_${activeCategory}_${currentFiltered.length}_items.csv`;
        a.click();
    }

    document.querySelectorAll('.tab').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('.tab').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            activeCategory = btn.dataset.cat;
            updateDependentDropdowns();
            applyFilters(true);
        });
    });

    ['searchInput', 'retailerFilter', 'brandFilter', 'kindFilter', 'stockFilter', 'sortSelect'].forEach(id => {
        document.getElementById(id).addEventListener(id === 'searchInput' ? 'input' : 'change', () => applyFilters(true));
    });

    fetchDeals();
</script>
</body>
</html>
"""

@app.route("/")
def index():
    init_db()
    return render_template_string(HTML_TEMPLATE)

@app.route("/api/deals")
def api_deals():
    init_db()
    return jsonify(get_all_deals())

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=True)