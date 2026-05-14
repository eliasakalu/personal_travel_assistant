;; In this file there is function for checking the Fact

;; --------------------------------------------------
;; Check visa
;; checks if user can enter destination
;; --------------------------------------------------
(= (check-visa $user $dest $days)
   (match &self (passport $user $passport)
      (match &self (visa-free $passport $dest $max-days)
         (<= $days $max-days))))


;; --------------------------------------------------
;; Check altitude
;; destination altitude must be lower than limit
;; --------------------------------------------------
(= (check-altitude $user $dest)
   (match &self (altitude-limit $user $limit)
      (match &self (dest-altitude $dest $meters)
         (< $meters $limit))))


;; --------------------------------------------------
;; Check dietary
;; halal must be abundant OR available
;; --------------------------------------------------
(= (check-dietary $user $dest)
   (match &self (dietary $user halal)
      (match &self (halal-available $dest $status)
         (or
            (== $status abundant)
            (== $status available)))))


;; --------------------------------------------------
;; Check budget
;; total trip cost < total budget
;; --------------------------------------------------
(= (check-budget $user $dest $days)
   (match &self (budget $user $total-budget)
      (match &self (hotel-cost-midrange $dest $hotel)
         (match &self (food-cost-halal $dest $food)
            (< (* (+ $hotel $food) $days)
               $total-budget)))))


;; --------------------------------------------------
;; Master rule
;; ALL checks must pass
;; --------------------------------------------------
(= (can-visit $user $dest $days)
   (match &self (passport $user $passport)
      (let $v (check-visa $user $dest)
      (let $a (check-altitude $user $dest)
      (let $d (check-dietary $user $dest)
      (let $b (check-budget $user $dest $days)
         (if (and $v (and $a (and $d $b)))
             True
             False)))))))