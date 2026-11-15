package main

import (
	"fmt"
	"sync"
)

type message struct {
	message string
}

type event int

const (
	private event = iota
	videocall
	group
)

type subscriber interface {
	Notify(message) error
	getID() string
}

type EmailSubscriber struct {
	id string
}

func (e *EmailSubscriber) getID() string {
	return e.id
}
func (e *EmailSubscriber) Notify(m message) error {
	fmt.Println("Message Recived", m.message, e.getID())
	return nil

}

type NotificationSystem struct {
	mu               sync.Mutex
	eventSubscribers map[event]map[string]subscriber
}

var n *NotificationSystem

func newNotificationSystem() *NotificationSystem {
	return &NotificationSystem{
		eventSubscribers: make(map[event]map[string]subscriber),
	}

}

func (n *NotificationSystem) Publish(e event, m message) {
	subscribers := []subscriber{} // why error here
	n.mu.Lock()
	for _, sub := range n.eventSubscribers[e] {
		subscribers = append(subscribers, sub)
	}
	n.mu.Unlock()
	for _, sub := range subscribers {
		sub.Notify(m)
	}
}

func (n *NotificationSystem) Subscribe(e event, s subscriber) error {
	// get the subscriber if it is present in map return else no
	n.mu.Lock()
	defer n.mu.Unlock()

	// initialize the inner map

	if n.eventSubscribers[e] == nil {
		n.eventSubscribers[e] = make(map[string]subscriber)
	}
	if sub, ok := n.eventSubscribers[e][s.getID()]; ok {
		fmt.Printf("%s already exists", sub.getID())
	}
	n.eventSubscribers[e][s.getID()] = s
	return nil
}

func (n *NotificationSystem) UnSubscribe(e event, s subscriber) error {
	n.mu.Lock()
	defer n.mu.Unlock()

	if sub, ok := n.eventSubscribers[e][s.getID()]; ok {
		delete(n.eventSubscribers[e], sub.getID())
		return nil
	}
	return nil
}

type publisher struct {
	name               string
	NotificationSystem *NotificationSystem
}

func (p *publisher) Publish(e event, m message) {
	p.NotificationSystem.Publish(e, m)

}

func main() {

	n := newNotificationSystem()

	P1 := publisher{
		name:               "Publisher1",
		NotificationSystem: n,
	}
	P2 := publisher{
		name:               "Publisher1",
		NotificationSystem: n,
	}

	sub1 := EmailSubscriber{
		id: "email1",
	}

	sub2 := EmailSubscriber{
		id: "email2",
	}

	m1 := message{
		message: "message 1",
	}
	m2 := message{
		message: "message 2",
	}

	n.Subscribe(private, &sub1)
	P1.Publish(private, m1)
	P2.Publish(group, m2)
	n.Subscribe(group, &sub2)
	n.Subscribe(group, &sub1)
	P2.Publish(group, m2)
}
