package main

import (
	"errors"
	"time"
)

type User struct {
	ID    int
	Name  string
	Email string
}

type PlanRepo interface {
	ListAvailable() []Plan
	GetByID(ID int) (Plan, error)
}

type Plans struct {
	plans []Plan
}

func (p Plans) ListAvailable() []Plan {
	return p.plans
}

func (p Plans) GetByID(ID int) (Plan, error) {

	for _, plan := range p.plans {
		if plan.ID == ID {
			return plan, nil
		}
	}
	return Plan{}, errors.New("Plan does not exist")
}

type Plan struct {
	ID           int
	Name         string
	DurationDays int
	PricePaisa   int64
	Benifit      []Benifit
}

type item struct {
	Qty   int
	Name  int
	Price int
}

type Cart struct {
	Items        []item
	DeliveryFees int64
	CartTotal    int64
}
type BenifitResult struct {
	discount       int64
	deliverywaived int64
	cashback       int64
}

type Benifit interface {
	ApplyBenifit(cart Cart) BenifitResult
	ApplyPhase() string
}

type ApplyDiscount struct {
	discount int64
	phase    string
}

func (b ApplyDiscount) ApplyBenifit(c Cart) BenifitResult {
	return BenifitResult{}
}

func (b ApplyDiscount) ApplyPhase() string {
	return b.phase
}

type SubState int

const (
	StatusActive SubState = iota + 1 // Zero value is invalid , not Active
	StatusCanceled
	StatusExpired
)

func (s SubState) String() string {
	switch s {
	case StatusActive:
		return "active"
	case StatusCanceled:
		return "canceled"
	case StatusExpired:
		return "expired"
	default:
		return "invalid"
	}

}

type Subscription struct {
	ID     int
	User   User
	Start  time.Time
	End    time.Time
	Plan   Plan
	Status SubState
}

func (s Subscription) IsActive(now time.Time) bool {
	return (s.Status == StatusActive || s.Status == StatusCanceled) &&
		!now.Before(s.Start) && now.Before(s.End)
}

type SubscriptionService struct {
	subs []Subscription
}

func (s *SubscriptionService) CreateIfNoActive() {}

func (s *SubscriptionService) UpdateSub() {}

func (s *SubscriptionService) CancelSub() {}

func (s *SubscriptionService) GetByID() {}

func main() {

	u1 := User{Name: "Name", ID: 1}

	planrepo := Plans{plans: []Plan{}}

	/*
		flow is like
		create user
		create plan
		create subscription

		user takes subscription

		Create a cart
		apply the benifit to the cart

		Merge the result.

		user cancles subscription

		change the date and update the result

	*/

}
