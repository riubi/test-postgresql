-- Попина Руслан, Вариант 20
-- Выберите автомобили (все поля таблицы), зарегистрированные в московском регионе. Сопоставьте первым двум цифрам серий паспортов водителей, число выполненных ими заказов.

-- Предыдущее задание:
-- Описание таксопарка. Включает в себя: автомобили, водителей, тарифы, заказы, информацию об оплате. Описания автомобилей состоят из: марки, класса (бизнес, эконом), госномера автомобиля, цвета, года выпуска. Водитель описывается: фамилией, именем, отчеством, датой рождения, ИНН, серией и номером паспорта. Описания тарифов состоят из: названия, указания времени суток (день/ночь), указания дальности поездки с точки зрения удалённости от центра Москвы (в пределах МКАД, за МКАД, Подмосковье), цена за километр пути. Заказы описываются: датой, временем, адресом подачи такси, предположительным адресом следования такси, количеством пассажиров, ориентировочной длиной маршрута. Информация об оплате состоит из указания заказа, указания тарифа, километража, стоимости.
-- В одном заказе тарифы не могут комбинироваться. Водители могут ездить на разных машинах на разные заказы.

-- Удаление таблиц на повторный запуск скрипта
DROP TABLE IF EXISTS payments CASCADE;
DROP TABLE IF EXISTS orders CASCADE;
DROP TABLE IF EXISTS tariffs CASCADE;
DROP TABLE IF EXISTS drivers CASCADE;
DROP TABLE IF EXISTS cars CASCADE;

-- Автомобили
CREATE TABLE cars (
    car_id           SERIAL PRIMARY KEY,
    brand            VARCHAR(50) NOT NULL,
    car_class        VARCHAR(10) NOT NULL CHECK (car_class IN ('business', 'economy')),
    license_plate    VARCHAR(15) NOT NULL UNIQUE,
    color            VARCHAR(30) NOT NULL,
    manufacture_year INTEGER NOT NULL CHECK (manufacture_year >= 1990 AND manufacture_year <= EXTRACT(YEAR FROM CURRENT_DATE))
);

-- Водители
CREATE TABLE drivers (
    driver_id       SERIAL PRIMARY KEY,
    last_name       VARCHAR(50) NOT NULL,
    first_name      VARCHAR(50) NOT NULL,
    patronymic      VARCHAR(50),
    birth_date      DATE NOT NULL CHECK (birth_date <= CURRENT_DATE - INTERVAL '18 years'),
    inn             CHAR(12) NOT NULL UNIQUE CHECK (inn ~ '^\d{12}$'),
    passport_series CHAR(4) NOT NULL CHECK (passport_series ~ '^\d{4}$'),
    passport_number CHAR(6) NOT NULL CHECK (passport_number ~ '^\d{6}$'),
    UNIQUE (passport_series, passport_number)
);

-- Тарифы
CREATE TABLE tariffs (
    tariff_id    SERIAL PRIMARY KEY,
    name         VARCHAR(100) NOT NULL,
    time_of_day  VARCHAR(10) NOT NULL CHECK (time_of_day IN ('day', 'night')),
    zone         VARCHAR(20) NOT NULL CHECK (zone IN ('inside_mkad', 'outside_mkad', 'moscow_region')),
    price_per_km NUMERIC(10, 2) NOT NULL CHECK (price_per_km > 0),
    UNIQUE (name, time_of_day, zone)
);

-- Заказы
CREATE TABLE orders (
    order_id            SERIAL PRIMARY KEY,
    order_date          DATE NOT NULL DEFAULT CURRENT_DATE,
    order_time          TIME NOT NULL DEFAULT CURRENT_TIME,
    pickup_address      VARCHAR(255) NOT NULL,
    destination_address VARCHAR(255) NOT NULL,
    passenger_count     INTEGER NOT NULL DEFAULT 1 CHECK (passenger_count >= 1 AND passenger_count <= 8),
    estimated_distance  NUMERIC(10, 2) NOT NULL CHECK (estimated_distance > 0),
    driver_id           INTEGER NOT NULL REFERENCES drivers(driver_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    car_id              INTEGER NOT NULL REFERENCES cars(car_id) ON DELETE RESTRICT ON UPDATE CASCADE
);

-- Оплата
CREATE TABLE payments (
    payment_id  SERIAL PRIMARY KEY,
    order_id    INTEGER NOT NULL UNIQUE REFERENCES orders(order_id) ON DELETE CASCADE ON UPDATE CASCADE,
    tariff_id   INTEGER NOT NULL REFERENCES tariffs(tariff_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    distance_km NUMERIC(10, 2) NOT NULL CHECK (distance_km > 0),
    total_cost  NUMERIC(12, 2) NOT NULL CHECK (total_cost >= 0)
);

-- Индексы
CREATE INDEX idx_orders_driver ON orders(driver_id);
CREATE INDEX idx_orders_car ON orders(car_id);
CREATE INDEX idx_orders_date ON orders(order_date);
CREATE INDEX idx_payments_tariff ON payments(tariff_id);

-- Данные
INSERT INTO cars (brand, car_class, license_plate, color, manufacture_year) VALUES
('Toyota Camry', 'business', 'A001AA77', 'black', 2022),
('Hyundai Solaris', 'economy', 'B123BC50', 'white', 2020),
('Mercedes E-Class', 'business', 'C456CD177', 'silver', 2023),
('Kia Rio', 'economy', 'E789EE99', 'yellow', 2021),
('Skoda Octavia', 'economy', 'H321HH750', 'gray', 2019),
('BMW 5 Series', 'business', 'K555KK197', 'black', 2023),
('Volkswagen Polo', 'economy', 'M777MM33', 'white', 2020);

INSERT INTO drivers (last_name, first_name, patronymic, birth_date, inn, passport_series, passport_number) VALUES
('Иванов', 'Петр', 'Сергеевич', '1985-03-15', '771234567890', '4510', '123456'),
('Сидоров', 'Алексей', 'Иванович', '1990-07-22', '772345678901', '4515', '234567'),
('Козлов', 'Дмитрий', 'Андреевич', '1988-11-08', '501234567890', '5012', '345678'),
('Петров', 'Николай', 'Викторович', '1992-05-30', '773456789012', '4520', '456789'),
('Смирнов', 'Владимир', 'Олегович', '1987-09-12', '781234567890', '7810', '567890');

INSERT INTO tariffs (name, time_of_day, zone, price_per_km) VALUES
('Econom', 'day', 'inside_mkad', 15.00),
('Econom', 'night', 'inside_mkad', 18.00),
('Econom', 'day', 'outside_mkad', 20.00),
('Business', 'day', 'inside_mkad', 25.00),
('Business', 'night', 'inside_mkad', 30.00),
('Business', 'day', 'moscow_region', 35.00);

INSERT INTO orders (order_date, order_time, pickup_address, destination_address, passenger_count, estimated_distance, driver_id, car_id) VALUES
('2025-01-10', '09:30:00', 'ул. Тверская, 1', 'Шереметьево', 2, 35.5, 1, 1),
('2025-01-10', '14:15:00', 'Красная площадь', 'ул. Арбат, 10', 1, 5.2, 2, 4),
('2025-01-11', '08:00:00', 'Домодедово', 'ул. Ленина, 25', 3, 45.0, 3, 2),
('2025-01-11', '22:30:00', 'ул. Новый Арбат, 5', 'Внуково', 1, 28.3, 1, 1),
('2025-01-12', '10:45:00', 'ВДНХ', 'Сити', 2, 12.8, 4, 6),
('2025-01-12', '16:00:00', 'Парк Горького', 'Лужники', 4, 7.5, 2, 4),
('2025-01-13', '07:15:00', 'ул. Мясницкая, 20', 'Курский вокзал', 1, 3.2, 5, 7);

INSERT INTO payments (order_id, tariff_id, distance_km, total_cost) VALUES
(1, 4, 36.2, 905.00),
(2, 1, 5.5, 82.50),
(3, 3, 47.1, 942.00),
(4, 5, 29.0, 870.00),
(5, 4, 13.2, 330.00),
(6, 1, 8.0, 120.00),
(7, 1, 3.5, 52.50);

-- Запрос 1: авто с московскими номерами
SELECT * FROM cars
WHERE license_plate ~ '(77|97|99|177|197|199|777|797|799|50|90|150|190|750|790)$';

-- Запрос 2: серия паспорта и кол-во заказов
SELECT 
    SUBSTRING(d.passport_series, 1, 2) AS passport_region,
    COUNT(o.order_id) AS orders_count
FROM drivers d
LEFT JOIN orders o ON d.driver_id = o.driver_id
GROUP BY SUBSTRING(d.passport_series, 1, 2)
ORDER BY passport_region;
