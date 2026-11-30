package tokenBucket

import (
	"errors"
	"sync"
	"time"
)

type UserTokens struct {
	key         string
	count       float64
	lastRequest time.Time
}

type TokenBucket struct {
	buckets    map[string]UserTokens
	capacity   int
	refillRate float64
	mu         sync.Mutex
}

func (t *TokenBucket) Allow(key string, now time.Time) bool {

	if key == "" {
		return false
	}
	t.mu.Lock()
	defer t.mu.Unlock()
	current, ok := t.buckets[key]
	if !ok {
		current = UserTokens{key: key, count: float64(t.capacity), lastRequest: now}
	}

	elapsed := now.Sub(current.lastRequest).Seconds()

	if elapsed < 0 {
		elapsed = 0
	}
	tokens := current.count + elapsed*float64(t.refillRate)
	current.count = min(float64(t.capacity), tokens)
	current.lastRequest = now

	if current.count < 1 {
		t.buckets[key] = current
		return false
	}
	current.count--
	t.buckets[key] = current
	return true
}

func NewTokenBucketRateLimiter(capacity int, refillRate float64) (*TokenBucket, error) {
	// Basic validation
	if capacity <= 0 {
		return nil, errors.New("capacity cannot zero or less")
	}
	if refillRate <= 0 {
		return nil, errors.New("refill rate cannot be zero or less")
	}
	return &TokenBucket{
		capacity:   capacity,
		refillRate: refillRate,
		buckets:    map[string]UserTokens{},
	}, nil
}
