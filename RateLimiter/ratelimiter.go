package RateLimiter

import (
	"RateLimiter/tokenBucket"
	"fmt"
	"time"
)

type RateLimiter interface {
	Allow(key string, now time.Time) bool
}

// func NewRateLimiter(capacity int, refillRate float64) *RateLimiter

// func (rl *RateLimiter) Allow() bool

// in token bucket we have
// map of key and count and last timestamp.
// refill rate , capacity

func main() {
	t, err := tokenBucket.NewTokenBucketRateLimiter(10, 10)
	if err != nil {
		panic(err)
	}

	for i := range 20 {
		if t.Allow("Hi", time.Now()) {
			fmt.Println("Request allowed ", i)
		} else {
			fmt.Println("Request did not allow", i)
			time.Sleep(time.Second)
		}

	}

}
