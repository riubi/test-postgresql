-- Попина Руслан, Вариант 20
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

-- Оплата (один заказ = один тариф)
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
