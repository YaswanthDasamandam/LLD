package main

import (
	"fmt"
	"time"
)

// simpler version. if consecutive n calls fail mark it open then after some time mark it closed.

type State int

const (
	Closed State = iota
	Open
	HalfOpen
)

type Outcome int

const (
	Success Outcome = iota
	Failure
)

type breaker struct {
	state           State
	openedAt        time.Time
	failurecount    int
	halfOpenSuccess int
	threshold       int
	now             func() time.Time
	resetTimeout    time.Duration
	trialCalls      int
	trialLimit      int
}

func (b *breaker) Allow() bool {
	switch b.state {
	case Closed:
		return true
	case Open:
		if b.openedAt.Add(b.resetTimeout).Before(b.now()) {
			b.state = HalfOpen
			b.trialCalls = 1
			b.halfOpenSuccess = 0
			return true
		}
	case HalfOpen:
		if b.trialCalls < b.trialLimit {
			b.trialCalls++
			return true
		}
	}

	return false
}

func (b *breaker) Report(o Outcome) {
	switch b.state {
	case Open:
	case Closed:
		switch o {
		case Failure:
			b.failurecount++
			if b.failurecount >= b.threshold {
				b.state = Open
				b.openedAt = b.now()
			}
		case Success:
			b.failurecount = 0
		}
	case HalfOpen:
		// Todo: handle the case for the report of the call that comes after Half open which was called when the state was close (stale report )
		switch o {
		case Failure:
			b.state = Open
			b.openedAt = b.now()
		case Success:
			b.halfOpenSuccess++
			if b.halfOpenSuccess >= b.trialLimit {
				b.state = Closed
			}
		}

	}
}

type clock struct {
	t time.Time
}

func (c *clock) Advance(d time.Duration) {
	c.t = c.t.Add(d)
}
func (c *clock) Now() time.Time {
	return c.t
}

func main() {
	c := clock{time.Now()}

	b := &breaker{threshold: 3, now: c.Now, resetTimeout: time.Second * 5, trialLimit: 1}

	fmt.Println(b.Allow())

	b.Report(Failure)
	b.Report(Failure)
	b.Report(Failure)
	// b.Report(Failure)
	fmt.Println(b.Allow())

	c.Advance(6 * time.Second)

	fmt.Println(b.Allow())

	// trial limit
	fmt.Println(b.Allow())

	b.Report(Success)

	fmt.Println(b.Allow())

}
