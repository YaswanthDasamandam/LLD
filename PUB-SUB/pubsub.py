from enum import Enum
from abc import ABC,abstractmethod

class Event(Enum):
    Private = 1
    Video = 2
    Group = 3
class Message():
    def __init__(self, message : str):
        self.message = message

class Subscriber(ABC):
    def __init__(self, id : str):
        self.id = id
    @abstractmethod
    def Notify(self, m : Message):
        # throw unimplemented error 
        raise NotImplementedError("Subclass must implement Notify method")
    @abstractmethod
    def getId(self):
        return self.id
class EmailSubscriber(Subscriber):
    def __init__(self,id:str):
        self.id = id 
    def Notify(self, m : Message):
        print("message recived" , m.message, "this is ", self.id)
    def getId(self):
        return super().getId()
class NotificationSystem:
    def __init__(self):
        self.eventToSub ={}
    
    def Publish (self,e :Event, m: Message):
        subs = self.eventToSub.get(e, set())
        for sub in subs:
            sub.Notify(m)
    def Subscribe(self,e : Event, sub : Subscriber):
        eventSubscribers = self.eventToSub.get(e,set())
        eventSubscribers.add(sub)
        self.eventToSub[e]= eventSubscribers
    def UnSubscribe(self, e: Event, sub: Subscriber):
        eventSubscribers = self.eventToSub.get(e,set())
        eventSubscribers.remove(sub)
        self.eventToSub[e]= eventSubscribers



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

    N.Subscribe(Event.Private,sub1)
    P1.publish(Event.Private,Message("message from P1"))
    N.Subscribe(Event.Group,sub2)
    N.Subscribe(Event.Group,sub1)
    P2.publish(Event.Group,Message("Message from P2 "))

    N.UnSubscribe(Event.Group,sub1)
    P2.publish(Event.Group,Message("Message from P2 after removing sub 1"))


if __name__ == "__main__":
    main()
