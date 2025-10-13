





import simpy
import itertools

env = simpy.Environment()

#################
### processes ###
#################

### process basics ###
######################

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



### 'source process' ###
########################

# only requires use of dest, not origin of entity
# a process that serves as the origin point of entities into the system/environment
# two examples of source processes...
# (use scenario 2, cleanly separate concerns from the true qualities of elements in the model)

### source process: type 1 #######
### process creates the entity ###
##################################

def source_process(env, dest, rate):
    i = 0
    while True:
        yield env.timeout(rate)
        yield dest.put(i)
        i += 1

### source process: type 2 ###################################
### process creates does not create the entity ###############
### still the point of origin for entities into the system ###
##############################################################

# true creator of the discreet entities, not itself passed to simpy as a process
next_id = itertools.count(0) #  one-liner, thread safe, C-fast.. not like yield gen

# source process, first process responsible for entering a discreet entity into our system
def source_process(env, dest, rate):
    while True:
        yield env.timeout(rate)
        _id = next(next_id)
        yield dest.put(_id)



#################
### Resources ###
#################

### Store ##################
### holds discree items ####
### (ie items, pkgs, id) ###
############################

# store.capacity:maximum number of items allowed
# store.items: list of current items
# len(store.items): how many items currently in the store
# Store.get():
#   - always removes the first (FIFO) entity in the store
#   - takes no arguments
# FilterStore.get():
#   - can be customized by a filter to only retrieve objects matching a given criterion.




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




### Container ##############
### continuous quantitiy ###
### liters, oz #############
############################

# Container: continuous quantity (liters)
tank = simpy.Container(env, capacity=100.0, init=20.0)
# how to use a Container
yield tank.get(5.0)     # blocks until >=5.0 available
yield tank.put(10.0)    # blocks until free space

env.process(source_process(env, dest = dest, rate = 3))
env.run(until=100)



###############################
### run sequence of process ###
###############################


# run sequence of process
import simpy, itertools
env = simpy.Environment()

next_id = itertools.count(0) #  one-liner, thread safe, C-fast.. not like yield gen
def source_process(env, dest, rate):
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



### place in a primary store ###
### otherwise ##################
### first/next available #######
################################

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







### place in a primary store ###
### otherwise ##################
### first/next available #######
################################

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





### to do ###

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
import itertools
import random
import numpy as np

# globals
env = simpy.Environment()
next_id = itertools.count(0)

class Pkg:
    def __init__(self, pkg_id, dest):
        self.pkg_id = pkg_id
        self.dest = dest



def populate_trailer(trailer, pkg_count, dest_count):

    # array of the unique values (dests) that will be generated
    numbers = np.arange(1, dest_count+1)
    # uniform random weights between 0 and 1.
    weights = np.random.rand(dest_count)
    # dividing by weights.sum() normalizes weights so they sum to 1.
    probabilities = weights / weights.sum() 
    # Generate one random number according to those probabilities
    # pkg = np.random.choice(numbers, p=probabilities)
    # generate sample 
    sample = np.random.choice(numbers, size=pkg_count, p=probabilities)
    
    # create empty trailer
    for i in sample: # iterate through sample populate trailer w/ sample + unique _id
        _id = next(next_id)
        _dest = i # pkg = np.random.choice(numbers, p=probabilities)
        pkg = Pkg(_id, _dest)
        yield trailer.put(pkg)


trailerA = simpy.Store(capacity = 1000)
env.process(populate_trailer(trailer = trailerA, pkg_count = 800, dest_count = 3))

trailerB = populate_trailer(pkg_count = 1000, dest_count = 3)
env.process(populate_trailer(trailer = trailerB, pkg_count = 800, dest_count = 3))

# using FilterStore so that we can yield packages where the carts have capacity
rollerA = simpy.FilterStore(capacity = 20)
rollerB = simpy.FilterStore(capacity = 20)


def trailer_to_roller(env, source, dest, rate):
    while True:
        yield env.timeout(rate)
        pkg = yield source.get()
        yield dest.put(pkg)
    ...


env.process(trailer_to_roller(env, source = trailerA, dest = rollerA, rate = 110))
env.process(trailer_to_roller(env, source = trailerB, dest = rollerB, rate = 110))


# class Cart:
#     def __init__(self, simpyStore):
#         self.simpyStore = simpyStore
#         self.hold = 0 # used to reserve space on a cart during roller->cart transition

cartA1 = simpy.Store(capacity = 8)
cartA2 = simpy.Store(capacity = 8)
cartA3 = simpy.Store(capacity = 8)

cartB1 = simpy.Store(capacity = 8)
cartB2 = simpy.Store(capacity = 8)
cartB3 = simpy.Store(capacity = 8)

# .hold used to reserve space on a cart during roller->cart transition
cartA1.hold = 0
cartA2.hold = 0
cartA3.hold = 0

cartB1.hold = 0
cartB2.hold = 0
cartB3.hold = 0

# cart chosen based on pkg, need a flexible rate
cartA1.rate = 100
cartA2.rate = 90
cartA3.rate = 80

cartB1.rate = 100
cartB2.rate = 90
cartB3.rate = 80


def roller_to_cart(env, source, dest_cart_map):
    while True:
        for pkg in source.items: # FIFO
            cart = dest_cart_map[pkg.pkg_dest]
            if (cart.capacity + cart.hold) < len(cart.items):
                cart.hold += 1 # reserve capacity before/during transition, entity not left in limbo
                pkg = yield source.get(lambda x: x.pkg_id == pkg.pkg_id)
                yield env.timeout(cart.rate)
                yield cart.put(pkg)
                cart.hold -= 1 # release the reserve

tA_2_cA_destdict = {1: cartA1,
                    2: cartA2,
                    3: cartA3,}

tB_2_cB_destdict = {1: cartB1,
                    2: cartB2,
                    3: cartB3,}

env.process(roller_to_cart(
    source = rollerA,
    dest_cart_map = tA_2_cA_destdict))


env.process(roller_to_cart(
    source = rollerB,
    dest_cart_map = tB_2_cB_destdict))




