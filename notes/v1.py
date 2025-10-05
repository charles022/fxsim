



import simpy
import itertools

env = simpy.Environment()

### process basics
# simpy takes 'generator functions' as processes
#   - not the generator created with it
#   - just as shown above
# the  call worker(env) creates a generator object
# simpy wraps the generator object in a simpy.events.Process instance
# Process object behaves as an Event that the environment can schedule and manage

# technically statisfies requirement
def my_process(env):
    ...
    yield env.timeout(5)
    ...

# slightly more practical example
def my_process(env, source, dest, rate):
    # rate ie wait time
    while True:
        item = yield source.get() # waits if source is empty
        yield env.timeout(rate)
        yield dest.put(item) # waits if dest is full

env.process(my_process(env))
env.run(until=10)



### 'source process'
# only requires use of dest, not origin of entity
# a process that serves as the origin point of entities into the system/environment
# two examples of source processes...
# (use scenario 2, cleanly separate concerns from the true qualities of elements in the model)


import simpy
import itertools
env = simpy.Environment()

### scenario 1: process creates the entity
def source_process(env, dest, rate):
    i = 0
    while True:
        yield env.timeout(rate)
        yield dest.put(i)
        i += 1

### scenario 2: process does not create the entity, but is still the origin point of enty for the entity into the system

# true creator of the discreet entities, not itself passed to simpy as a process
next_id = itertools.count(0) #  one-liner, thread safe, C-fast.. not like yield gen

# source process, first process responsible for entering a discreet entity into our system
def source_process(env, dest, rate):
    while True:
        yield env.timeout(rate)
        _id = next(next_id)
        yield dest.put(_id)



# Store: for discrete items ie pkgs, id
dest = simpy.Store(env, capacity=10)
# how to use a Store
yield dest.put("pkg-1") #blocks if full
pkg = yield binA.get()  # blocks if empty

## Store supports single-entity get/put
## ~could~ get/put a batch of entities...
##    - may not be best practice?
##    - careful to consider the blocking nature
##    - may be better to use Container
##    - may be able to pass a list of entity ids to put(), then get() will return that list
##    - may be able to consume/put multiple by iterating through
## not recommended
## get/put a batch of entities
## def producer(env, store):
##     batch = [f"item_{i}" for i in range(3)]
##     yield store.put(batch)
##     print(f"{env.now}: put batch of 3 items")
## 
## def consumer(env, store):
##     batch = yield store.get()
##     print(f"{env.now}: got batch of items: {batch}")
## 
## sequentially consume multiple entities (careful with blocking) 
## def consumer(env, store, n):
##     items = [yield store.get() for _ in range(n)]
##     print(f"{env.now}: got {n} items: {items}")


# Container: continuous quantity (liters)
tank = simpy.Container(env, capacity=100.0, init=20.0)
# how to use a Container
yield tank.get(5.0)     # blocks until >=5.0 available
yield tank.put(10.0)    # blocks until free space


env.process(source_process(env, dest = dest, rate = 3))
env.run(until=100)


# run sequence of process
import simpy, itertools
env = simpy.Environment()

def source_process(env, dest, rate, prefix: str):
    i = 0
    while True:
        yield env.timeout(rate)
        _id = prefix + str(next(next_id))
        yield dest.put(_id)


def cart_source_process(env, dest, rate, prefix: str):
    while True:
        yield env.timeout(rate)
        _id = prefix + str(next(next_id))
        yield dest.put(_id)

def my_process(env, source, dest, rate):
    # rate ie wait time
    while True:
        item = yield source.get() # waits if source is empty
        yield env.timeout(rate)
        yield dest.put(item) # waits if dest is full



def init_cart_source(env, total,
                     entity = simpy.Store(capacity=8)
                     dest = cart_que,
                     rate = None):
    for _ in total:
        if rate is not None:
            env.timeout(rate)
        dest.put(entity)

# alternate
cart_total = 10
cart_capacity = 8
cart_que = simpy.Store(env, capacity = cart_total)
for _ in cart_capacity:
    cart_que.put(simpy.Container(capacity = cart_capacity))
    

# alternate
def init_cart_que(
        cart_total = 10
        cart_capacity = 8
        ) -> simpy.Store:
    cart_que = simpy.Store(env, capacity = cart_total)
    for _ in cart_capacity:
        cart_que.put(simpy.Store(capacity = cart_capacity))
    return cart_que
cart_que = init_cart_que()


# alternate

# populate entity source/origin
cart_unload_area = simpy.Store(capacity = 5)
def init_cart(cart_total = 10,
              cart_capacity = 8,
              cart_origin = cart_unload_area,
              ) -> simpy.Store:
    # populate the carts, starting in the unload
    # does not provide distinct id or any unique features for carts
    # ??? will this work? will simpy track them without unique names?
    for _ in range(cart_total):
        yield cart_origin.put(simpy.Store(capacity = cart_capacity))
env.process(init_cart)

roller = simpy.Store(capacity = 15) # origin of pkgs, called dest in source_pkg
def source_pkg(
        total = 100,
        dest = roller, # technically the origin location?
        prefix = 'pkg_',
        env = None, #only needed if populating with timeout
        rate = None,
        ) -> str: # pkg_id entity
    # pkgs start on rollers
    i = itertools.count(0)
    for _ in range(total)
        if rate is not None:
            env.timeout(rate)
        _id = prefix + str(next(i))
        yield dest.put(_id)
env.process(source_pkg)

def loader(
        env,
        rate = 2):
    while True:
        entity = yield source.get() # holds pkg once pkg available, until cart available
        cart.
        cart = yield cart_unload_area.get() # holds cart until pkg is put on cart

''' for loading to one of several...'''
''' try creating a special store for each pkg handler action inside their process...
    that way we can get across several sources and only get from the next available source if we've
    not already grabbed from an available one. this would allow us to leverage the simpy.AnyOf
    without the blocking thing

    ... or, just do a While True over a for loop to continuously check then return 

    ... the AnyOf approach should be fine if our after we get() then we have a timeout so that the
    next request cant go forward

    or, the ph store would work nicely too...
    the ph_process gets the pkg and immediately puts it to their store which has a capacity of 1
    ... that way, if we try to get several entities very quickly, the first will block the others...
    ... though, the other requests would stay active, but we could cancel them before the timeout is
    complete or before we even start the timeout or go to the next one.
'''

import simpy
from simpy.events import AnyOf


ph = simpy.Store(capacity = 1)

def ph_process(env, cart, rate):
    while True:
        entity = yield cart.get()

        env.timeout(rate)
        dest.put
    hold = simpy.Store
    entity = yield source.get()














def put_to_any(env, stores, item):
    hold = simpy.Store(capacity = 1)

    hold_process = lambda cart: hold.put(yield cart.get())

    # Fast path: if any store has space now, just use it (no races, no cancels).
    for s in stores:
        if len(s.items) < s.capacity:
            yield s.put(item)
            return s


    # Otherwise, race multiple put-requests and take the first that fits.
    reqs = [hold_proces(cart) for cart in area]
    done = yield AnyOf(env, reqs)          # OR: yield reqs[0] | reqs[1] | reqs[2] ...


    # Identify the winning request (the event that completed)
    winner_evt = next(iter(done))

    # Cancel all other outstanding requests so the item isn't duplicated
    for r in reqs:
        if r is not winner_evt and not r.processed:
            r.cancel()

    # Return the store we actually put into (optional)
    return stores[reqs.index(winner_evt)]

# Demo
def producer(env, stores):
    for i in range(6):
        picked = yield env.process(put_to_any(env, stores, i))
        print(f"{env.now}: put {i} into {picked}")

env = simpy.Environment()
A = simpy.Store(env, capacity=2)
B = simpy.Store(env, capacity=1)
C = simpy.Store(env, capacity=1)
env.process(producer(env, [A, B, C]))
env.run()


def put_two(env, s1, s2, item):
    r1, r2 = s1.put(item), s2.put(item)
    done = yield (r1 | r2)
    if r1 in done:
        if not r2.processed: r2.cancel()
        return s1
    else:
        if not r1.processed: r1.cancel()
        return s2


def driver():
    if location == 'unload_que'
        search = True
        while True:
            while search:
                for cart in unload_area:
                    if len(cart.items) == cart.capacity:
                        cart = yield unload_area(cart)
                        search = False

        
            

        entity = source.get()
        cart = 








# alternate
cart_total = 10
cart_unload_que = cart_total
cart_capacity = 8

cart_que = simpy.S

def cart_source(cart_total = 10):
    for _ in 



def source_process(env, dest, rate):
    i = 0
    while True:
        yield env.timeout(rate)
        yield dest.put(i)
        i += 1

cart_que = simpy.Store(env, capacity = 5)
cart_source = source_process(env,
                             dest = cart_que,
                             rate = 3,
                             prefix = 'cart_')


                            

loc_a = simpy.Store(env, capacity = 10)
loc_b = simpy.Store(env, capacity = 10)
loc_c = simpy.Store(env, capacity = 10)


source = source_process(env, dest = loc_a, rate = 1)
loader_a = my_process(env, source = loc_a, dest = loc_b, rate = 2)
loader_b = my_process(env, source = loc_b, dest = loc_c, rate = 3)


env.process(source)
env.process(loader_a)
env.process(loader_b)

env.run(until=100)














# run sequence of process
import simpy, itertools
env = simpy.Environment()

next_id = itertools.count(0) #  one-liner, thread safe, C-fast.. not like yield gen
def source_process(env, prefix, dest, rate):
    while True:
        yield env.timeout(rate)
        _id = next(next_id)
        yield dest.put(_id)


def my_process(env, source, dest, rate):
    # rate ie wait time
    while True:
        item = yield source.get() # waits if source is empty
        yield env.timeout(rate)
        yield dest.put(item) # waits if dest is full



loc_a = simpy.Store(env, capacity = 10)
loc_b = simpy.Store(env, capacity = 10)
loc_c = simpy.Store(env, capacity = 10)


source = source_process(env, dest = loc_a, rate = 1)
loader_a = my_process(env, source = loc_a, dest = loc_b, rate = 2)
loader_b = my_process(env, source = loc_b, dest = loc_c, rate = 3)


env.process(source)
env.process(loader_a)
env.process(loader_b)

env.run(until=100)

