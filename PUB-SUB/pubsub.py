from enum import Enum
from abc import ABC,abstractmethod

class Event(Enum):
    PRIVATE = 1
    VIDEO = 2
    GROUP = 3
class Message:
    def __init__(self, message : str):
        self.message = message

class Subscriber(ABC):
    def __init__(self, id : str):
        self._id = id
    @abstractmethod
    def Notify(self, m : Message):
        # throw unimplemented error 
        raise NotImplementedError("Subclass must implement Notify method")
    @property
    def id(self):
        return self._id

class EmailSubscriber(Subscriber):
    def __init__(self,id:str):
        self._id = id 
    def Notify(self, m : Message):
        print("message recived" , m.message, "this is ", self.id)
    def getId(self):
        return super().getId()
class NotificationSystem:
    def __init__(self):
        self.eventToSub ={}
    def Publish (self,event :Event, m: Message):
        subs = self.eventToSub.get(event,{})
        for sub in subs.values():
            sub.Notify(m)
    def Subscribe(self,event : Event, sub : Subscriber):
        subscribers = self.eventToSub.setdefault(event,{})
        if sub.id  in subscribers:
            raise ValueError(f"{sub.id} already exist in the system.")
        subscribers[sub.id] = sub

    def UnSubscribe(self, event: Event, sub: Subscriber):
        subscribers = self.eventToSub.get(event)
        if sub.id not in subscribers:
            raise ValueError(f"{sub.id} does not exist in the system.")
        del subscribers[sub.id]
        if not subscribers:
            del self.eventToSub[event]



class Publisher():
    def __init__(self, n : NotificationSystem ):
        self.n = n 
    def publish(self,event:Event, message:Message):
        self.n.Publish(event,message)



def main():
    N = NotificationSystem()
    P1 = Publisher(N)
    P2 = Publisher(N)

    sub1 = EmailSubscriber("Email1")
    sub2 = EmailSubscriber("Email2")

    N.Subscribe(Event.PRIVATE,sub1)
    P1.publish(Event.PRIVATE,Message("message from P1"))
    N.Subscribe(Event.GROUP,sub2)
    N.Subscribe(Event.GROUP,sub1)
    P2.publish(Event.GROUP,Message("Message from P2 "))

    N.UnSubscribe(Event.GROUP,sub1)
    P2.publish(Event.GROUP,Message("Message from P2 after removing sub 1"))


if __name__ == "__main__":
    main()
