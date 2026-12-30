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
)

type Outcome int

const (
	Success Outcome = iota
	Failure
)

type breaker struct {
	state        State
	openedAt     time.Time
	failurecount int
	threshold    int
	now          func() time.Time
	resetTimeout time.Duration
}

func (b *breaker) Allow() bool {
	switch b.state {
	case Closed:
		return true
	case Open:
		if b.openedAt.Add(b.resetTimeout).Before(b.now()) {
			b.state = Closed
			return true
		}
	}
	return false
}

func (b *breaker) Report(o Outcome) {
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

	b := &breaker{threshold: 3, now: c.Now, resetTimeout: time.Second * 5}

	fmt.Println(b.Allow())

	b.Report(Failure)
	b.Report(Failure)
	b.Report(Failure)
	// b.Report(Failure)
	fmt.Println(b.Allow())

	c.Advance(6 * time.Second)

	fmt.Println(b.Allow())
}
