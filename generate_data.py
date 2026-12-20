import csv
import random
from datetime import date, timedelta
from faker import Faker

fake = Faker('tr_TR')
random.seed(42)     
Faker.seed(42)

musteri_Sayi = 5000    
START_DATE = date(2024, 12, 1)
END_DATE = date(2026, 11, 30)


def write_csv(filename, headers, rows):
    """Satırları data/ klasöründeki CSV dosyasına yazar."""
    with open(f'data/{filename}', 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)
    print(filename, len(rows), 'satır')


def random_date(start, end):
    """start ile end arasında rastgele bir tarih döndürür."""
    total_days = (end - start).days
    return start + timedelta(days=random.randint(0, total_days))


# 1) KATEGORİLER

def generate_categories():
    categories = [
        ('Elektronik', None),      # id 1
        ('Kitap', None),           # 2
        ('Telefon', 1),            # 3, Elektronik'in altı
        ('Bilgisayar', 1),         #4
        ('Roman', 2),              #5
        ('Akıllı Telefon', 3),     #6, Telefon'un altı
        ('Dizüstü', 4),            #7
    ]
    return categories



# 2) ÇALIŞANLAR

def generate_employees():

    employees = [
        (fake.name(), None, 'Merkez'),     # id 1  Genel Müdür
        (fake.name(), 1, 'Marmara'),       # id 2  Bölge Müdürü
        (fake.name(), 1, 'Ege'),           # id 3  Bölge Müdürü
        (fake.name(), 2, 'Marmara'),       # id 4  Takım Lideri
        (fake.name(), 3, 'Ege'),           # id 5  Takım Lideri
        (fake.name(), 4, 'Marmara'),       # id 6  Satış Temsilcisi
        (fake.name(), 4, 'Marmara'),       # id 7  Satış Temsilcisi
        (fake.name(), 5, 'Ege'),           # id 8  Satış Temsilcisi
        (fake.name(), 5, 'Ege'),           # id 9  Satış Temsilcisi
    ]
    return employees



# 3) KAMPANYALAR

def generate_campaigns():
    campaigns = [
        ('Sevgililer Günü 2025',  date(2025, 2, 7),   date(2025, 2, 14),  'social'),  # id 1
        ('Bahar Fırsatları 2025', date(2025, 4, 1),   date(2025, 4, 15),  'sms'),     # 2
        ('Efsane Cuma 2025',      date(2025, 11, 21), date(2025, 11, 30), 'social'),  # 3
        ('Yaz İndirimi 2026',     date(2026, 7, 1),   date(2026, 7, 20),  'email'),   # 4
        ('Efsane Cuma 2026',      date(2026, 11, 20), date(2026, 11, 30), 'social'),  # 5
    ]
    return campaigns


def find_campaign(day, campaigns):
    """O gün bir kampanya varsa id'sini, yoksa None döndürür."""
    for i in range(len(campaigns)):
        name, start, end, channel = campaigns[i]
        if start <= day <= end:
            return i + 1     
    return None



# 4) MÜŞTERİLER

def generate_customers(count):
    """Faker ile rastgele müşteri üretir."""
    cities = ['İstanbul', 'Ankara', 'İzmir', 'Bursa', 'Trabzon']
    city_weights = [40, 20, 15, 10, 15]
    segments = ['retail', 'wholesale', 'vip']
    segment_weights = [70, 20, 10]

    rows = []
    for _ in range(count):
        name = fake.name()
        city = random.choices(cities, weights=city_weights)[0]
        # Son 30 günde kayıt olmasın sipariş verecek vakti olsun
        signup_date = random_date(START_DATE, END_DATE - timedelta(days=30))
        segment = random.choices(segments, weights=segment_weights)[0]
        rows.append((name, city, signup_date, segment))


    rows.sort(key=lambda c: c[2])
    return rows


# 5) ÜRÜNLER


PRODUCT_SETTINGS = {
    5: ('Roman',             90,   450, 0.20, 0.01),
    6: ('Akıllı Telefon',  8000, 40000, 0.12, 0.10), # iadesi yüksek
    7: ('Dizüstü',        15000, 60000, 0.10, 0.04),
}


def generate_products():
    rows = []
    for category_id in PRODUCT_SETTINGS:
        name, min_price, max_price, margin, return_rate = PRODUCT_SETTINGS[category_id]
        for i in range(1, 11):                    
            product_name = name + ' Model ' + str(i)
            price = round(random.uniform(min_price, max_price), 2)
            cost = round(price * (1 - margin), 2)
            rows.append((product_name, category_id, price, cost))
    return rows


# 6) SİPARİŞLER

def generate_orders(customers, campaigns):
    rows = []
    for i in range(len(customers)):
        customer_id = i + 1
        signup_date = customers[i][2]

        # Kaç sipariş verecek?
        order_count = random.choices([1, 2, 3, 5], weights=[60, 20, 12, 8])[0]

        for _ in range(order_count):
            last_date = min(signup_date + timedelta(days=365), END_DATE)
            order_date = random_date(signup_date, last_date)

            # Kampanya etkisi: %20 ihtimalle tarihi bir kampanyanın içine taşı
            if random.random() < 0.20:
                campaign = random.choices(campaigns, weights=[3, 1, 6, 3, 7])[0]
                name, start, end, channel = campaign
                if start >= signup_date and end <= last_date:
                    order_date = random_date(start, end)

            # Durum: son 7 gündekiler yolda, eskiler teslim edildi ya da iptal
            if (END_DATE - order_date).days < 7:
                status = random.choice(['pending', 'shipped'])
            else:
                status = random.choices(['delivered', 'cancelled'], weights=[92, 8])[0]

            campaign_id = find_campaign(order_date, campaigns)
            rows.append((order_date, customer_id, status, campaign_id))

    rows.sort(key=lambda o: o[0])
    return rows


# 7) SİPARİŞ KALEMLERİ
def generate_order_items(orders, products):
    rows = []
    for i in range(len(orders)):
        order_id = i + 1
        campaign_id = orders[i][3]

        item_count = random.choices([1, 2, 3], weights=[60, 30, 10])[0]
        for _ in range(item_count):
            index = random.randint(0, len(products) - 1) 
            product_id = index + 1
            unit_price = products[index][2]
            quantity = random.choices([1, 2, 3], weights=[80, 15, 5])[0]


            if campaign_id is not None:
                discount = random.choice([0.10, 0.15, 0.20])
            else:
                discount = 0

            rows.append((order_id, product_id, quantity, unit_price, discount))
    return rows


# 8) İADELER

def generate_returns(order_items, orders, products):
    reasons = ['Hasarlı ürün', 'Beklentiyi karşılamadı', 'Yanlış ürün gönderildi', 'Fikir değişikliği']
    reason_weights = [30, 35, 10, 25]

    rows = []
    for i in range(len(order_items)):
        order_item_id = i + 1
        order_id, product_id, quantity, unit_price, discount = order_items[i]
        order_date, customer_id, status, campaign_id = orders[order_id - 1]

        if status != 'delivered': # sadece teslim edilenler iade edilir
            continue

        category_id = products[product_id - 1][1]
        return_rate = PRODUCT_SETTINGS[category_id][4]

        if random.random() < return_rate:
            return_date = order_date + timedelta(days=random.randint(3, 30))
            if return_date <= END_DATE:
                reason = random.choices(reasons, weights=reason_weights)[0]
                rows.append((order_item_id, return_date, reason))
    return rows






if __name__ == '__main__':
    categories = generate_categories()
    employees = generate_employees()
    campaigns = generate_campaigns()
    customers = generate_customers(musteri_Sayi)
    products = generate_products()
    orders = generate_orders(customers, campaigns)
    order_items = generate_order_items(orders, products)
    returns = generate_returns(order_items, orders, products)

    write_csv('categories.csv', ['name', 'parent_id'], categories)
    write_csv('employees.csv', ['name', 'manager_id', 'region'], employees)
    write_csv('campaigns.csv', ['name', 'start_date', 'end_date', 'channel'], campaigns)
    write_csv('customers.csv', ['name', 'city', 'signup_date', 'segment'], customers)
    write_csv('products.csv', ['name', 'category_id', 'price', 'cost'], products)
    write_csv('orders.csv', ['order_date', 'customer_id', 'status', 'campaign_id'], orders)
    write_csv('order_items.csv', ['order_id', 'product_id', 'quantity', 'unit_price', 'discount'], order_items)
    write_csv('returns.csv', ['order_item_id', 'return_date', 'reason'], returns)
    print('CSV dosyaları üretildi.')