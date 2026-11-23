package main

import "errors"

type User struct {
	Id    int
	Name  string
	Email string
}

type PlanRepo interface {
	ListAvailable() []Plan
	GetByID(id int) (Plan, error)
}

type Plans struct {
	plans []Plan
}

func (p Plans) ListAvailable() []Plan {
	return p.plans
}

func (p Plans) GetByID(id int) (Plan, error) {

	for _, plan := range p.plans {
		if plan.Id == id {
			return plan, nil
		}
	}
	return Plan{}, errors.New("Plan does not exist")
}

type Plan struct {
	Id           int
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
type BenifitResult struct{}

type Benifit interface {
	ApplyBenifit(cart Cart) BenifitResult
	ApplyPhase() string
}

func main() {

}
