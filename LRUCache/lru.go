package main

import (
	"fmt"
	"strings"
	"sync"
)

type Node struct {
	key      string
	value    string
	next     *Node
	previous *Node
}

type LRUCache struct {
	store map[string]*Node
	len   int64
	cap   int64
	head  *Node
	tail  *Node
	mu    sync.Mutex
}

func (l *LRUCache) RemoveLast() bool {
	l.mu.Lock()
	defer l.mu.Unlock()
	return l.helperRemoveLast()
}

func (l *LRUCache) helperRemoveLast() bool {
	if l.tail.previous == l.head {
		return false
	}
	last := l.tail.previous
	last.previous.next = last.next
	last.next.previous = last.previous
	l.len--
	delete(l.store, last.key)
	return true
}

func (l *LRUCache) MoveToTop(key string) bool {
	l.mu.Lock()
	defer l.mu.Unlock()
	return l.helperMoveToTop(key)
}

func (l *LRUCache) helperMoveToTop(key string) bool {
	node, ok := l.store[key]
	if !ok || node == nil {
		return false
	}
	if node == l.head.next {
		return true
	}
	node.previous.next = node.next
	node.next.previous = node.previous

	node.previous = l.head
	node.next = l.head.next
	l.head.next.previous = node
	l.head.next = node
	return true
}

func (l *LRUCache) AddKey(key string, value string) bool {
	l.mu.Lock()
	defer l.mu.Unlock()
	node, ok := l.store[key]
	if ok && node != nil {
		node.value = value
		l.helperMoveToTop(key)
		return true
	}

	if l.cap <= 0 {
		return false
	}
	if l.len == l.cap {
		l.helperRemoveLast()
	}
	node = &Node{key: key, value: value}
	l.store[key] = node

	node.previous = l.head
	node.next = l.head.next
	l.head.next.previous = node
	l.head.next = node
	l.len++

	return true
}

func (l *LRUCache) Searchkey(key string) (string, bool) {
	l.mu.Lock()
	defer l.mu.Unlock()
	if l.len == 0 {
		return "", false
	}
	node, ok := l.store[key]
	if !ok || node == nil {
		return "", false
	}
	l.helperMoveToTop(key)
	return node.value, true
}

func (l *LRUCache) Remove(key string) bool {
	l.mu.Lock()
	defer l.mu.Unlock()
	return l.helperRemove(key)
}

func (l *LRUCache) helperRemove(key string) bool {
	if l.len == 0 {
		return false
	}
	node, ok := l.store[key]
	if !ok || node == nil {
		return false
	}
	node.previous.next = node.next
	node.next.previous = node.previous
	l.len--

	delete(l.store, key)
	return true
}

func NewLRUCache(cap int64) *LRUCache {

	head := Node{}
	tail := Node{}
	head.next = &tail
	tail.previous = &head
	return &LRUCache{
		len:   0,
		cap:   cap,
		store: map[string]*Node{},
		head:  &head,
		tail:  &tail,
	}
}

func (l *LRUCache) String() string {
	l.mu.Lock()
	defer l.mu.Unlock()
	var result strings.Builder

	for node := l.head.next; node != l.tail; node = node.next {
		fmt.Fprintf(&result, "%s:%s ", node.key, node.value)
	}
	fmt.Fprintf(&result, "Length %d: Capacity %d ", l.len, l.cap)
	return result.String()
}

func main() {

	l := NewLRUCache(10)
	fmt.Println(l.Searchkey("Key1"))
	l.AddKey("key1", "value1")
	fmt.Println(l.Searchkey("key1"))
	fmt.Println(l)
	l.AddKey("A", "1")
	l.AddKey("B", "2")
	fmt.Println(l)
	l.AddKey("C", "3")
	l.Searchkey("A")
	fmt.Println(l)

}
