package main

import (
"container/heap"
"context"
"crypto/rand"
"encoding/hex"
"errors"
"fmt"
"sync"
"time"
)

// ==========================================
// 1. TASK
// ==========================================

type Task interface {
Run() error
}

type TaskStatus int

const (
TaskCreated TaskStatus = iota
TaskRunning
TaskCompleted
TaskFailed
)

type ScheduledTask struct {
id string
task Task
status TaskStatus
retries int
maxRetries int
runAt time.Time
version int64
}

// ==========================================
// 2. HEAP
// ==========================================

// Heap stores only scheduling metadata.
// Actual tasks are stored in the map.

type HeapEntry struct {
taskID string
runAt time.Time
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
*h = append(\*h, x.(HeapEntry))
}

func (h *TaskHeap) Pop() any {
old := *h
n := len(old)

    item := old[n-1]
    *h = old[:n-1]

    return item

}

// ==========================================
// 3. SCHEDULER INTERFACE
// ==========================================

type Scheduler interface {
AddTask(Task, time.Time) (string, error)
UpdateTask(string, time.Time) error
DeleteTask(string) error
Start() error
Stop()
}

// ==========================================
// 4. SCHEDULER STATUS
// ==========================================

type SchedulerStatus int

const (
Created SchedulerStatus = iota
Running
Stopping
Stopped
)

// ==========================================
// 5. SCHEDULER IMPLEMENTATION
// ==========================================

type schedulerImpl struct {
mu sync.Mutex

    // Task storage
    heap  TaskHeap
    tasks map[string]*ScheduledTask

    // Communication
    notify chan struct{}
    jobs   chan *ScheduledTask

    // Lifecycle
    status SchedulerStatus

    ctx    context.Context
    cancel context.CancelFunc

    workerCount int

    workerWg sync.WaitGroup

    loopDone   chan struct{}
    stoppedCh  chan struct{}
    stopOnce   sync.Once

}

func NewScheduler(workerCount, queueCapacity int) (Scheduler, error) {
if workerCount <= 0 {
return nil, errors.New("worker count must be positive")
}

    if queueCapacity < 0 {
    	return nil, errors.New("queue capacity cannot be negative")
    }

    ctx, cancel := context.WithCancel(context.Background())

    s := &schedulerImpl{
    	heap:        make(TaskHeap, 0),
    	tasks:       make(map[string]*ScheduledTask),
    	notify:      make(chan struct{}, 1),
    	jobs:        make(chan *ScheduledTask, queueCapacity),
    	status:      Created,
    	ctx:         ctx,
    	cancel:      cancel,
    	workerCount: workerCount,
    	loopDone:    make(chan struct{}),
    	stoppedCh:   make(chan struct{}),
    }

    heap.Init(&s.heap)

    return s, nil

}

// ==========================================
// 6. ADD TASK
// ==========================================

func (s \*schedulerImpl) AddTask(
task Task,
runAt time.Time,
) (string, error) {

    if task == nil {
    	return "", errors.New("task cannot be nil")
    }

    s.mu.Lock()

    if s.status == Stopping || s.status == Stopped {
    	s.mu.Unlock()
    	return "", errors.New("scheduler is stopping or stopped")
    }

    id, err := generateID()
    if err != nil {
    	s.mu.Unlock()
    	return "", err
    }

    scheduled := &ScheduledTask{
    	id:         id,
    	task:       task,
    	status:     TaskCreated,
    	retries:    0,
    	maxRetries: 0,
    	runAt:      runAt,
    	version:    1,
    }

    s.tasks[id] = scheduled

    heap.Push(&s.heap, HeapEntry{
    	taskID:  id,
    	runAt:   runAt,
    	version: scheduled.version,
    })

    s.mu.Unlock()

    s.notifyScheduler()

    return id, nil

}

// ==========================================
// 7. UPDATE TASK
// ==========================================

func (s \*schedulerImpl) UpdateTask(
id string,
runAt time.Time,
) error {

    s.mu.Lock()

    if s.status == Stopping || s.status == Stopped {
    	s.mu.Unlock()
    	return errors.New("scheduler is stopping or stopped")
    }

    task, exists := s.tasks[id]

    if !exists {
    	s.mu.Unlock()
    	return errors.New("task not found or already dispatched")
    }

    // Update scheduling metadata
    task.runAt = runAt
    task.version++

    // Push a new heap entry.
    // Old entry becomes stale.
    heap.Push(&s.heap, HeapEntry{
    	taskID:  id,
    	runAt:   runAt,
    	version: task.version,
    })

    s.mu.Unlock()

    s.notifyScheduler()

    return nil

}

// ==========================================
// 8. DELETE TASK
// ==========================================

func (s \*schedulerImpl) DeleteTask(id string) error {

    s.mu.Lock()

    if s.status == Stopping || s.status == Stopped {
    	s.mu.Unlock()
    	return errors.New("scheduler is stopping or stopped")
    }

    _, exists := s.tasks[id]

    if !exists {
    	s.mu.Unlock()
    	return errors.New("task not found or already dispatched")
    }

    // Lazy deletion.
    // Heap entry will be ignored later.
    delete(s.tasks, id)

    s.mu.Unlock()

    s.notifyScheduler()

    return nil

}

// ==========================================
// 9. NOTIFICATION
// ==========================================

func (s \*schedulerImpl) notifyScheduler() {
select {
case s.notify <- struct{}{}:
default:
// A notification is already pending.
}
}

// ==========================================
// 10. START
// ==========================================

func (s \*schedulerImpl) Start() error {

    s.mu.Lock()

    if s.status != Created {
    	s.mu.Unlock()
    	return errors.New("scheduler can only be started once")
    }

    s.status = Running

    // Start workers
    for i := 0; i < s.workerCount; i++ {
    	s.workerWg.Add(1)
    	go s.worker()
    }

    // Start scheduler event loop
    go s.eventLoop()

    s.mu.Unlock()

    return nil

}

// ==========================================
// 11. EVENT LOOP
// ==========================================

func (s \*schedulerImpl) eventLoop() {
defer close(s.loopDone)

    for {
    	entry, wait, exists := s.peekNext()

    	if !exists {
    		select {
    		case <-s.notify:
    			continue

    		case <-s.ctx.Done():
    			return
    		}
    	}

    	if wait > 0 {
    		timer := time.NewTimer(wait)

    		select {
    		case <-timer.C:
    			// Time to check the heap.

    		case <-s.notify:
    			stopTimer(timer)
    			continue

    		case <-s.ctx.Done():
    			stopTimer(timer)
    			return
    		}

    		continue
    	}

    	// Task is due.
    	_ = entry

    	task := s.popDue()

    	if task == nil {
    		continue
    	}

    	// Send task to worker pool.
    	select {
    	case s.jobs <- task:
    		// Successfully dispatched.

    	case <-s.ctx.Done():
    		// Shutdown requested.
    		return
    	}
    }

}

func stopTimer(timer \*time.Timer) {
if !timer.Stop() {
select {
case <-timer.C:
default:
}
}
}

// ==========================================
// 12. PEEK NEXT VALID TASK
// ==========================================

func (s \*schedulerImpl) peekNext() (
HeapEntry,
time.Duration,
bool,
) {

    s.mu.Lock()
    defer s.mu.Unlock()

    for s.heap.Len() > 0 {

    	entry := s.heap[0]

    	task, exists := s.tasks[entry.taskID]

    	// Remove stale entries.
    	if !exists || task.version != entry.version {
    		heap.Pop(&s.heap)
    		continue
    	}

    	return entry, time.Until(entry.runAt), true
    }

    return HeapEntry{}, 0, false

}

// ==========================================
// 13. POP DUE TASK
// ==========================================

func (s *schedulerImpl) popDue() *ScheduledTask {

    s.mu.Lock()
    defer s.mu.Unlock()

    for s.heap.Len() > 0 {

    	entry := s.heap[0]

    	task, exists := s.tasks[entry.taskID]

    	// Ignore stale entries.
    	if !exists || task.version != entry.version {
    		heap.Pop(&s.heap)
    		continue
    	}

    	// Not due yet.
    	if entry.runAt.After(time.Now()) {
    		return nil
    	}

    	heap.Pop(&s.heap)

    	// Remove from pending task store.
    	delete(s.tasks, entry.taskID)

    	task.status = TaskRunning

    	return task
    }

    return nil

}

// ==========================================
// 14. WORKER
// ==========================================

func (s \*schedulerImpl) worker() {

    defer s.workerWg.Done()

    // Workers continue consuming until jobs is closed.
    // This allows queued jobs to drain during shutdown.
    for task := range s.jobs {
    	s.executeTask(task)
    }

}

// ==========================================
// 15. EXECUTE TASK
// ==========================================

func (s *schedulerImpl) executeTask(task *ScheduledTask) {

    for {
    	err := task.task.Run()

    	if err == nil {
    		task.status = TaskCompleted
    		return
    	}

    	if task.retries >= task.maxRetries {
    		task.status = TaskFailed
    		return
    	}

    	task.retries++
    }

}

// ==========================================
// 16. STOP
// ==========================================

func (s \*schedulerImpl) Stop() {

    s.stopOnce.Do(func() {

    	s.mu.Lock()

    	if s.status == Created {
    		s.status = Stopped
    		s.cancel()
    		close(s.stoppedCh)
    		s.mu.Unlock()
    		return
    	}

    	if s.status == Running {
    		s.status = Stopping
    	}

    	s.mu.Unlock()

    	// Signal event loop to stop.
    	s.cancel()

    	// Wait for event loop to exit.
    	<-s.loopDone

    	// Event loop is no longer sending jobs.
    	// Closing jobs tells workers to drain and exit.
    	close(s.jobs)

    	// Wait for all workers.
    	s.workerWg.Wait()

    	s.mu.Lock()
    	s.status = Stopped
    	s.mu.Unlock()

    	close(s.stoppedCh)
    })

    // Also supports concurrent Stop calls.
    <-s.stoppedCh

}

// ==========================================
// 17. ID GENERATION
// ==========================================

func generateID() (string, error) {

    bytes := make([]byte, 16)

    if _, err := rand.Read(bytes); err != nil {
    	return "", err
    }

    return hex.EncodeToString(bytes), nil

}

// ==========================================
// 18. SAMPLE TASK IMPLEMENTATION
// ==========================================

type EmailTask struct {
Recipient string
}

func (e EmailTask) Run() error {

    fmt.Println("Sending email to:", e.Recipient)

    return nil

}

// ==========================================
// 19. MAIN
// ==========================================

func main() {

    scheduler, err := NewScheduler(5, 10)

    if err != nil {
    	panic(err)
    }

    err = scheduler.Start()

    if err != nil {
    	panic(err)
    }

    email := EmailTask{
    	Recipient: "example@email.com",
    }

    // Schedule task
    id, err := scheduler.AddTask(
    	email,
    	time.Now().Add(5*time.Second),
    )

    if err != nil {
    	panic(err)
    }

    fmt.Println("Scheduled task:", id)

    // Example update
    // scheduler.UpdateTask(id, time.Now().Add(10*time.Second))

    // Example delete
    // scheduler.DeleteTask(id)

    time.Sleep(7 * time.Second)

    // Graceful shutdown
    scheduler.Stop()

    fmt.Println("Scheduler stopped")

}
