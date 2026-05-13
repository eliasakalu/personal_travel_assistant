;; This file is the Source of truth for the system and metta query can access it

;; -------------------------------------------------------------------
;; User Profile
;; this atom describe who the travler is and his info as sample

;; How much money elias has for the whole trip (in USD)
(budget user_elias 5000)

;; elias's daily spending limit
(daily-limit user_elias 120)

;; What kind of food elias eats
(dietary user_elias halal)

;; Maximum hours Elias wants to travel/commute in a single day
(max-travel-hour user_elias 4)

;; Elias's passport nationality affects visa rules so we must used that
(passport user_elias ET)

;; Physical constraint Elias can't handle high altitude
(altitude-limit user_elias 3000)

;; Preferred hotel tier: budget | mid-range | luxury during the vacation
(hotel-preference user_elias mid-range)

;; Travel style: cultural | adventure | relaxing | beach
(travel-style user_elias cultural)

;; Group Status: solo | couple | family
(group-size user_elias solo)

;; Languages Elias speaks
(speaks user_elias english)
(speaks user_elias amharic)


;; -------------------------------------------------------------------
;; Visa Rules
;; FIX: destination names must EXACTLY match city names used in queries
;; Rule:  (visa-free  passport  destination-city  days)

(visa-free ET istanbul 90)
(visa-free ET ankara 90)
(visa-free ET georgia 365)
(visa-free ET tbilisi 365)
(visa-free ET nairobi 90)
(visa-free ET addis-ababa 90)

;; visa requiring countries
(requires-visa ET france)
(requires-visa ET paris)
(requires-visa ET usa)
(requires-visa ET new-york)
(requires-visa ET uk)
(requires-visa ET london)
(requires-visa ET mexico)
(requires-visa ET mexico-city)


;; -------------------------------------------------------------------
;; Destinations Fact
;; dest-altitude, city, max-meters, halal-availability..

;; destinations altitude (in meters)
(dest-altitude istanbul 200)
(dest-altitude nairobi 1800)
(dest-altitude addis-ababa 2400)
(dest-altitude cusco 3400)
(dest-altitude mexico 2240)
(dest-altitude tbilisi 500)
(dest-altitude paris 35)

;; halal food availability
(halal-available istanbul abundant)
(halal-available nairobi available)
(halal-available addis-ababa abundant)
(halal-available cusco limited)
(halal-available mexico available)
(halal-available tbilisi available)
(halal-available paris available)

;; Average mid-range hotel cost per night (USD)
(hotel-cost-midrange istanbul 70)
(hotel-cost-midrange nairobi 80)
(hotel-cost-midrange addis-ababa 60)
(hotel-cost-midrange cusco 65)
(hotel-cost-midrange mexico 75)
(hotel-cost-midrange tbilisi 55)
(hotel-cost-midrange paris 150)

;; Average daily food cost (USD) for halal diet
(food-cost-halal istanbul 25)
(food-cost-halal nairobi 20)
(food-cost-halal addis-ababa 15)
(food-cost-halal cusco 30)
(food-cost-halal mexico 30)
(food-cost-halal tbilisi 20)
(food-cost-halal paris 50)


;; -------------------------------------------------------------------
;; Activities the tourist can do — altitude and hours it takes
(activity-requires hot-air-balloon altitude-ok 0)
(activity-requires bosphorus-cruise travel-hours 2)
(activity-requires cappadocia-hike altitude-ok 1200)
(activity-requires hagia-sophia travel-hours 1)
(activity-requires grand-bazaar travel-hours 1)
(activity-requires topkapi-palace travel-hours 1)