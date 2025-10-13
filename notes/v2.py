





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





