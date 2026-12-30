package taskscheduler

import (
	"container/heap"
	"context"
	"crypto/rand"
	"encoding/hex"
	"errors"
	"sync"
	"time"
)

type taskStatus int

const (
	TaskCreated taskStatus = iota
	TaskRunning
	TaskFailed
	TaskCompleted
)

type ScheduledTask struct {
	id         string
	Task       Task
	status     taskStatus
	retries    int
	maxRetries int
	runAt      time.Time
	version    int64
}

type Task interface {
	Run() error
}

type Scheduler interface {
	AddTask(Task, time.Time) (string, error)
	UpdateTask(string, time.Time) error
	DeleteTask(string) error
	Start() error
	Stop()
}

type SchedulerStatus int

const (
	Created SchedulerStatus = iota
	Running
	Stopping
	Stopped
)

type HeapEntry struct {
	taskID  string
	runAt   time.Time
	version int64
}

type TaskHeap []HeapEntry

func (h TaskHeap) Len() int {
	return len(h)
}
func (h TaskHeap) Less(i, j int) bool {
	return h[i].runAt.Before(h[j].runAt)
}
func (h TaskHeap) Swap(i, j int) {
	h[i], h[j] = h[j], h[i]
}
func (h *TaskHeap) Push(x any) {
	*h = append(*h, x.(HeapEntry))
}
func (h *TaskHeap) Pop() any {
	old := *h
	n := len(old)
	item := old[n-1]
	*h = old[:n-1]
	return item
}

type scheduler struct {
	mu    sync.Mutex
	heap  TaskHeap
	tasks map[string]*ScheduledTask

	jobs   chan *ScheduledTask
	notify chan struct{}

	status SchedulerStatus

	ctx    context.Context
	cancel context.CancelFunc

	workerCount int
	workerWg    sync.WaitGroup
}

func (s *scheduler) AddTask(
	task Task,
	runAt time.Time,
) (string, error) {
	if task == nil {
		return "", errors.New("task cannot be nil")
	}
	s.mu.Lock()

	if s.status == Stopped || s.status == Stopped {
		s.mu.Unlock()
		return "", errors.New("scheduler is stopping or stopped")
	}

	id, err := generateID()
	if err != nil {
		s.mu.Unlock()
		return "", errors.New("Error while generating id ")
	}

	scheduled := &ScheduledTask{
		id:         id,
		Task:       task,
		status:     TaskCreated,
		retries:    0,
		maxRetries: 0,
		runAt:      runAt,
		version:    1,
	}
	s.tasks[id] = scheduled

	heap.Push(&s.heap, HeapEntry{id, runAt, int64(scheduled.version)})

	return "", nil
}
func generateID() (string, error) {
	bytes := make([]byte, 16)
	if _, err := rand.Read(bytes); err != nil {
		return "", err
	}
	return hex.EncodeToString(bytes), nil
}
func (s *scheduler) UpdateTask(
	id string,
	runAt time.Time,
) error {
	s.mu.Lock()
	if s.status == Stopped || s.status == Stopped {
		s.mu.Unlock()
		return errors.New("scheduler is stopping or stopped")
	}

	task, exists := s.tasks[id]

	if !exists {
		s.mu.Unlock()
		return errors.New("task not found or already dispatched")
	}

	task.runAt = runAt
	task.version++

	heap.Push(&s.heap, HeapEntry{taskID: id, runAt: runAt, version: task.version})
	s.mu.Unlock()

	s.notifyScheduler()
	return nil

}

func (s *scheduler) notifyScheduler() {
	select {
	case s.notify <- struct{}{}:
	default:
		// We are just waking if there is an error that means notification is happening
	}
}

func (s *scheduler) DeleteTask(
	id string) error {
	s.mu.Lock()

	if s.status == Stopped || s.status == Stopped {
		s.mu.Unlock()
		return errors.New("scheduler is stopping or stopped")
	}

	_, exists := s.tasks[id]
	if !exists {
		s.mu.Unlock()
		return errors.New("task not found or alredy dispatched")
	}

	delete(s.tasks, id)
	s.mu.Unlock()
	s.notifyScheduler()

	return nil
}

func (s *scheduler) Start() error { return nil }

func (s *scheduler) eventLoop() {
	// defer close(s.loopDone)
	// for {

	// }
}

func (s *scheduler) Stop() {}

func NewScheduler(workerCount, queueCapacity int) (Scheduler, error) {
	if workerCount <= 0 {
		return nil, errors.New("worker count must be positive")
	}

	if queueCapacity < 0 {
		return nil, errors.New("capacity cannot be negative")
	}
	ctx, cancel := context.WithCancel(context.Background())

	s := &scheduler{
		heap:        make(TaskHeap, 0),
		tasks:       make(map[string]*ScheduledTask),
		notify:      make(chan struct{}, 1),
		jobs:        make(chan *ScheduledTask, queueCapacity),
		status:      Created,
		ctx:         ctx,
		cancel:      cancel,
		workerCount: workerCount,
	}
	heap.Init(&s.heap)
	return s, nil
}

// func main() {
// 	var s Scheduler

// 	var t1 ScheduledTask

// 	s.AddTask(t1.Task, time.Now())

// }
