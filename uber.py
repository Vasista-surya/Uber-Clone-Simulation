# uber_dsa_focus_heap.py
# DSA-style Uber simulation — focus on 8 required features + Ride Details + Exit
# Core DS: B+ Tree (persistent) + Skip List (dynamic)
# Supporting: Stack (SLL head-only), Queue (SLL), Deque (DLL)

import math
import random

# -------------------------
# Singly Linked List Node
class SLLNode:
    def __init__(self, data):
        self.data = data
        self.next = None

# Stack (SLL head-only)
class Stack:
    def __init__(self):
        self.head = None

    def push(self, data):
        node = SLLNode(data)
        node.next = self.head
        self.head = node

    def pop(self):
        if not self.head:
            return None
        data = self.head.data
        self.head = self.head.next
        return data

    def peek(self):
        return None if not self.head else self.head.data

    def is_empty(self):
        return self.head is None

# Queue using SLL (front + rear)
class Queue:
    def __init__(self):
        self.front = None
        self.rear = None

    def enqueue(self, data):
        node = SLLNode(data)
        if not self.rear:
            self.front = self.rear = node
        else:
            self.rear.next = node
            self.rear = node

    def dequeue(self):
        if not self.front:
            return None
        data = self.front.data
        self.front = self.front.next
        if not self.front:
            self.rear = None
        return data

    def is_empty(self):
        return self.front is None

# Doubly linked list and Deque
class DLLNode:
    def __init__(self, data):
        self.data = data
        self.prev = None
        self.next = None

class Deque:
    def __init__(self):
        self.front = None
        self.rear = None

    def add_rear(self, data):
        node = DLLNode(data)
        if not self.rear:
            self.front = self.rear = node
        else:
            self.rear.next = node
            node.prev = self.rear
            self.rear = node

    def remove_front(self):
        if not self.front:
            return None
        data = self.front.data
        self.front = self.front.next
        if self.front:
            self.front.prev = None
        else:
            self.rear = None
        return data

    def iterate(self):
        res = []
        cur = self.front
        while cur:
            res.append(cur.data)
            cur = cur.next
        return res

# -------------------------
# Skip List
class SLNode:
    def __init__(self, key=None, value=None):
        self.key = key
        self.value = value
        self.next = None
        self.down = None

class SkipList:
    def __init__(self, max_levels=6):
        self.max_levels = max_levels
        self.top = SLNode(-math.inf, None)
        cur = self.top
        for _ in range(max_levels - 1):
            below = SLNode(-math.inf, None)
            cur.down = below
            cur = below

    def _find_update_stack(self, key):
        st = Stack()
        cur = self.top
        while cur:
            while cur.next and cur.next.key < key:
                cur = cur.next
            st.push(cur)
            cur = cur.down
        return st

    def search(self, key):
        cur = self.top
        while cur:
            while cur.next and cur.next.key < key:
                cur = cur.next
            if cur.next and cur.next.key == key:
                return cur.next.value
            cur = cur.down
        return None

    def insert(self, key, value):
        update = self._find_update_stack(key)
        if update.is_empty():
            return
        prev = update.pop()
        if prev.next and prev.next.key == key:
            prev.next.value = value
            return
        new_node = SLNode(key, value)
        new_node.next = prev.next
        prev.next = new_node
        down_node = new_node
        level = 1
        while level < self.max_levels and random.random() < 0.5:
            if update.is_empty():
                break
            prev_up = update.pop()
            promoted = SLNode(key, value)
            promoted.next = prev_up.next
            prev_up.next = promoted
            promoted.down = down_node
            down_node = promoted
            level += 1

    def delete(self, key):
        cur = self.top
        deleted = False
        while cur:
            while cur.next and cur.next.key < key:
                cur = cur.next
            if cur.next and cur.next.key == key:
                cur.next = cur.next.next
                deleted = True
            cur = cur.down
        return deleted

    def base_iter(self):
        cur = self.top
        while cur.down:
            cur = cur.down
        res = []
        node = cur.next
        while node:
            res.append((node.key, node.value))
            node = node.next
        return res

# -------------------------
# B+ Tree simplified
class BPlusLeaf:
    def __init__(self):
        self.keys = []
        self.values = []
        self.next = None

class BPlusInternal:
    def __init__(self):
        self.keys = []
        self.children = []

class BPlusTree:
    def __init__(self, t=3):
        self.t = t
        self.root = BPlusLeaf()

    def _find_leaf(self, node, key):
        cur = node
        while isinstance(cur, BPlusInternal):
            i = 0
            while i < len(cur.keys) and key >= cur.keys[i]:
                i += 1
            cur = cur.children[i]
        return cur

    def search(self, key):
        leaf = self._find_leaf(self.root, key)
        for i, k in enumerate(leaf.keys):
            if k == key:
                return leaf.values[i]
        return None

    def insert(self, key, value):
        root = self.root
        if isinstance(root, BPlusLeaf) and len(root.keys) < (2 * self.t - 1):
            self._insert_into_leaf(root, key, value)
        else:
            if isinstance(root, BPlusLeaf) and len(root.keys) == (2 * self.t - 1):
                new_leaf = BPlusLeaf()
                mid = self.t
                new_leaf.keys = root.keys[mid:]
                new_leaf.values = root.values[mid:]
                root.keys = root.keys[:mid]
                root.values = root.values[:mid]
                new_leaf.next = root.next
                root.next = new_leaf
                new_root = BPlusInternal()
                new_root.keys = [new_leaf.keys[0]]
                new_root.children = [root, new_leaf]
                self.root = new_root
                self._insert_nonfull(new_root, key, value)
            else:
                self._insert_nonfull(root, key, value)

    def _insert_into_leaf(self, leaf, key, value):
        i = 0
        while i < len(leaf.keys) and leaf.keys[i] < key:
            i += 1
        if i < len(leaf.keys) and leaf.keys[i] == key:
            leaf.values[i] = value
            return
        leaf.keys.insert(i, key)
        leaf.values.insert(i, value)

    def _insert_nonfull(self, node, key, value):
        if isinstance(node, BPlusLeaf):
            self._insert_into_leaf(node, key, value)
            if len(node.keys) == 2 * self.t:
                self._split_leaf(node)
            return
        i = 0
        while i < len(node.keys) and key >= node.keys[i]:
            i += 1
        child = node.children[i]
        self._insert_nonfull(child, key, value)
        for idx, ch in enumerate(node.children):
            if isinstance(ch, BPlusLeaf) and len(ch.keys) >= 2 * self.t:
                self._split_leaf(ch)
            if isinstance(ch, BPlusInternal) and len(ch.keys) >= 2 * self.t:
                self._split_internal(node, idx)

    def _split_leaf(self, leaf):
        parent, idx = self._find_parent(self.root, leaf)
        new_leaf = BPlusLeaf()
        mid = self.t
        new_leaf.keys = leaf.keys[mid:]
        new_leaf.values = leaf.values[mid:]
        leaf.keys = leaf.keys[:mid]
        leaf.values = leaf.values[:mid]
        new_leaf.next = leaf.next
        leaf.next = new_leaf
        if parent is None:
            new_root = BPlusInternal()
            new_root.keys = [new_leaf.keys[0]]
            new_root.children = [leaf, new_leaf]
            self.root = new_root
        else:
            parent.keys.insert(idx, new_leaf.keys[0])
            parent.children.insert(idx + 1, new_leaf)

    def _split_internal(self, parent, child_idx):
        child = parent.children[child_idx]
        mid = self.t - 1
        new_internal = BPlusInternal()
        new_internal.keys = child.keys[mid + 1:]
        new_internal.children = child.children[mid + 1:]
        mid_key = child.keys[mid]
        child.keys = child.keys[:mid]
        child.children = child.children[:mid + 1]
        parent.keys.insert(child_idx, mid_key)
        parent.children.insert(child_idx + 1, new_internal)

    def _find_parent(self, node, target):
        if node is target:
            return (None, 0)
        if isinstance(node, BPlusLeaf):
            return (None, 0)
        for i, ch in enumerate(node.children):
            if ch is target:
                return (node, i)
            if isinstance(ch, BPlusInternal):
                p = self._find_parent(ch, target)
                if p[0] is not None:
                    return p
            if isinstance(ch, BPlusLeaf) and ch is target:
                return (node, i)
        return (None, 0)

    def range_query(self, low, high):
        leaf = self._find_leaf(self.root, low)
        res = []
        cur = leaf
        while cur:
            for i, k in enumerate(cur.keys):
                if k < low:
                    continue
                if k > high:
                    return res
                res.append((k, cur.values[i]))
            cur = cur.next
        return res

# -------------------------
# Heap for driver ratings
class HeapNode:
    def __init__(self, driver_id, rating):
        self.driver_id = driver_id
        self.rating = rating
        self.next = None

class MaxHeapLL:
    def __init__(self):
        self.head = None

    def insert(self, driver_id, rating):
        new_node = HeapNode(driver_id, rating)
        new_node.next = self.head
        self.head = new_node
        self._heapify()

    def _heapify(self):
        if not self.head or not self.head.next:
            return
        swapped = True
        while swapped:
            swapped = False
            prev, curr = None, self.head
            while curr and curr.next:
                if curr.rating < curr.next.rating:
                    nxt = curr.next
                    curr.next = nxt.next
                    nxt.next = curr
                    if prev:
                        prev.next = nxt
                    else:
                        self.head = nxt
                    prev = nxt
                    swapped = True
                else:
                    prev = curr
                    curr = curr.next

    def get_top_k(self, k):
        res, temp, count = [], self.head, 0
        while temp and count < k:
            res.append((temp.driver_id, temp.rating))
            temp = temp.next
            count += 1
        return res


# -------------------------
# Min Heap for driver earnings (new feature)
class MinHeapNode:
    def __init__(self, driver_id, earnings):
        self.driver_id = driver_id
        self.earnings = earnings
        self.next = None


class MinHeapLL:
    def __init__(self):
        self.head = None

    def insert(self, driver_id, earnings):
        new_node = MinHeapNode(driver_id, earnings)
        new_node.next = self.head
        self.head = new_node
        self._heapify()

    def update_earnings(self, driver_id, additional_earnings):
        temp = self.head
        while temp:
            if temp.driver_id == driver_id:
                temp.earnings += additional_earnings
                self._heapify()
                return
            temp = temp.next
        self.insert(driver_id, additional_earnings)

    def _heapify(self):
        if not self.head or not self.head.next:
            return
        swapped = True
        while swapped:
            swapped = False
            prev, curr = None, self.head
            while curr and curr.next:
                if curr.earnings > curr.next.earnings:
                    nxt = curr.next
                    curr.next = nxt.next
                    nxt.next = curr
                    if prev:
                        prev.next = nxt
                    else:
                        self.head = nxt
                    prev = nxt
                    swapped = True
                else:
                    prev = curr
                    curr = curr.next

    def get_top_k_by_earnings(self, k):
        res, temp, count = [], self.head, 0
        while temp and count < k:
            res.append((temp.driver_id, temp.earnings))
            temp = temp.next
            count += 1
        return res


# -------------------------
# Uber App Focused
class UberAppFocused:
    def __init__(self):
        self.users = BPlusTree(t=2)
        self.drivers = BPlusTree(t=2)
        self.ride_history = BPlusTree(t=2)
        self.online = SkipList(max_levels=5)
        self.request_q = Queue()
        self.pending = Stack()
        self.fares = Deque()
        self.next_ride_id = 1000
        self.driver_heap = MaxHeapLL()  # heap for driver ratings
        self.driver_earnings = MinHeapLL()  # NEW: heap for driver earnings

    def input_int(self, prompt):
        while True:
            try:
                return int(input(prompt))
            except:
                print("Enter integer.")

    # --- Feature implementations ---

    def user_profile(self):
        print("User Profile Management:\n1.Add\n2.Update\n3.Search")
        choice = input("choice: ").strip()
        if choice == "1":
            uid = self.input_int("User ID: ")
            name = input("Name: ").strip()
            self.users.insert(uid, {"name": name})
            print("User inserted.")
        elif choice == "2":
            uid = self.input_int("User ID to update: ")
            rec = self.users.search(uid)
            if not rec:
                print("User not found."); return
            name = input("New name: ").strip()
            rec["name"] = name
            self.users.insert(uid, rec)
            print("User updated.")
        elif choice == "3":
            uid = self.input_int("User ID to search: ")
            rec = self.users.search(uid)
            print("User record:", rec if rec else "Not found")
        else:
            print("Invalid.")

    def register_driver(self):
        did = self.input_int("Driver ID: ")
        name = input("Driver name: ").strip()
        x, y = map(int, input("Location x y: ").split())
        self.drivers.insert(did, {"name": name, "location": (x, y), "online": False})
        print("Driver registered.")

    def driver_ratings_feature(self):
        print("Driver Rating DB:\n1.Add Rating\n2.Top-K drivers")
        c = input("choice: ").strip()
        if c == "1":
            did = self.input_int("Driver ID to rate: ")
            rec = self.drivers.search(did)
            if not rec:
                print("Driver not found."); return
            r = float(input("Rating (0-5): "))
            self.driver_heap.insert(did, r)
            print("Rating added.")
        elif c == "2":
            k = self.input_int("k (top k): ")
            topk = self.driver_heap.get_top_k(k)
            print("Top-k drivers (did, rating):", topk)
        else:
            print("Invalid.")

    def go_online_offline(self):
        print("1.Go Online  2.Go Offline")
        c = input("choice: ").strip()
        if c == "1":
            did = self.input_int("Driver ID to go online: ")
            rec = self.drivers.search(did)
            if not rec: print("Driver not found."); return
            if rec["online"]: print("Already online."); return
            rec["online"] = True
            self.drivers.insert(did, rec)
            self.online.insert(did, rec["location"])
            print("Driver online.")
        elif c == "2":
            did = self.input_int("Driver ID to go offline: ")
            rec = self.drivers.search(did)
            if not rec: print("Driver not found."); return
            if not rec["online"]: print("Already offline."); return
            rec["online"] = False
            self.drivers.insert(did, rec)
            self.online.delete(did)
            print("Driver offline.")
        else: print("Invalid.")

    def nearest_driver_matching(self):
        px, py = map(int, input("Passenger location x y: ").split())
        base = self.online.top
        while base.down: base = base.down
        nd = base.next
        nearest = None; min_d = float('inf')
        while nd:
            did = nd.key; loc = nd.value
            dx = loc[0]-px; dy = loc[1]-py
            d = dx*dx + dy*dy
            if d < min_d: min_d = d; nearest = (did, loc)
            nd = nd.next
        if not nearest: print("No online drivers."); return
        did, loc = nearest
        drec = self.drivers.search(did)
        print(f"Nearest driver: ID={did}, loc={loc}, info={drec}")

    def request_and_assign(self):
        uid = self.input_int("User ID requesting: ")
        urec = self.users.search(uid)
        if not urec: print("User not found."); return
        px, py = map(int, input("Pickup x y: ").split())
        ride_id = self.next_ride_id; self.next_ride_id += 1
        self.request_q.enqueue((ride_id, uid, px, py))
        print(f"Request queued with ride_id {ride_id}. Now assigning next.")
        item = self.request_q.dequeue()
        if not item: print("No requests."); return
        rid, uid, px, py = item
        base = self.online.top
        while base.down: base = base.down
        nd = base.next
        nearest = None; min_d = float('inf')
        while nd:
            did = nd.key; loc = nd.value
            dx = loc[0]-px; dy = loc[1]-py
            d = dx*dx + dy*dy
            if d < min_d: min_d = d; nearest = (did, loc)
            nd = nd.next
        if not nearest:
            print("No online drivers; request remains queued."); self.request_q.enqueue((rid, uid, px, py)); return
        did, loc = nearest
        self.online.delete(did)
        ride_info = {"ride_id": rid, "user_id": uid, "driver_id": did,
                     "pickup": (px, py), "driver_loc": loc, "status": "assigned"}
        self.ride_history.insert(rid, ride_info)
        self.pending.push(ride_info)
        print(f"Ride {rid} assigned to driver {did} (dist^2={min_d}).")

    def cancellation_handling(self):
        info = self.pending.pop()
        if not info: print("No pending rides to cancel."); return
        info["status"] = "cancelled"
        rid = info["ride_id"]
        self.ride_history.insert(rid, info)
        did = info["driver_id"]
        drec = self.drivers.search(did)
        if drec:
            drec["online"] = True
            self.drivers.insert(did, drec)
            self.online.insert(did, drec["location"])
        print(f"Ride {rid} cancelled and driver {did} back online.")

    def surge_pricing_trigger(self):
        cx, cy = map(int, input("Center x y: ").split())
        r = self.input_int("Radius: ")
        r2 = r*r
        base = self.online.top
        while base.down: base = base.down
        nd = base.next
        cnt = 0; in_list = []
        while nd:
            did = nd.key; loc = nd.value
            dx = loc[0]-cx; dy = loc[1]-cy
            if dx*dx + dy*dy <= r2: cnt+=1; in_list.append(did)
            nd = nd.next
        snap_id = self.next_ride_id; self.next_ride_id += 1
        self.drivers.insert(snap_id, {"snapshot_center": (cx,cy), "radius": r, "count": cnt, "drivers": in_list})
        print(f"Surge snapshot {snap_id} stored with {cnt} drivers in range.")

    def ride_details_view(self):
        rid = self.input_int("Ride ID to view: ")
        r = self.ride_history.search(rid)
        if not r: print("Ride not found.")
        else: print("Ride record:", r)

    # NEW: Trip Completion Feature
    def complete_trip(self):
        info = self.pending.pop()
        if not info: print("No pending rides to complete."); return
        
        dx, dy = map(int, input("Dropoff location x y: ").split())
        ride_id = info["ride_id"]
        pickup = info["pickup"]
        
        dist = math.sqrt((dx - pickup[0])**2 + (dy - pickup[1])**2)
        base_fare = 5.0
        per_km_rate = 2.0
        fare = base_fare + (dist * per_km_rate)
        
        info["status"] = "completed"
        info["dropoff"] = (dx, dy)
        info["distance"] = dist
        info["fare"] = fare
        self.ride_history.insert(ride_id, info)
        
        driver_earnings = fare * 0.8
        did = info["driver_id"]
        self.driver_earnings.update_earnings(did, driver_earnings)
        
        self.fares.add_rear({"ride_id": ride_id, "fare": fare, "driver_id": did})
        
        drec = self.drivers.search(did)
        if drec:
            drec["online"] = True
            self.drivers.insert(did, drec)
            self.online.insert(did, drec["location"])
        
        print(f"Ride {ride_id} completed! Fare: ${fare:.2f}, Driver earnings: ${driver_earnings:.2f}")

    # NEW: Driver Earnings Feature
    def driver_earnings_feature(self):
        print("Driver Earnings:\n1.View driver earnings\n2.Top-K earners")
        c = input("choice: ").strip()
        if c == "1":
            did = self.input_int("Driver ID: ")
            temp = self.driver_earnings.head
            while temp:
                if temp.driver_id == did:
                    print(f"Driver {did} total earnings: ${temp.earnings:.2f}")
                    return
                temp = temp.next
            print("No earnings record found for this driver.")
        elif c == "2":
            k = self.input_int("k (top k): ")
            topk = self.driver_earnings.get_top_k_by_earnings(k)
            print("Top-k highest earning drivers (did, earnings):", topk)
        else:
            print("Invalid.")

    # NEW: Ride Analytics Feature
    def ride_analytics(self):
        print("\n--- Ride Analytics ---")
        fare_list = self.fares.iterate()
        total_fare = sum(f["fare"] for f in fare_list)
        
        print(f"Total completed rides: {len(fare_list)}")
        print(f"Total fare collected: ${total_fare:.2f}")
        print(f"Average fare per ride: ${total_fare/len(fare_list):.2f}" if fare_list else "No completed rides")
        
        print("\nTop 3 highest earning drivers:")
        top3 = self.driver_earnings.get_top_k_by_earnings(3)
        for did, earnings in top3:
            print(f"  Driver {did}: ${earnings:.2f}")

    # Main menu
    def menu(self):
        while True:
            print("\n--- Uber DSA Focused Menu ---")
            print("1) User Profile Management (B+ Tree)")
            print("2) Register Driver (B+ Tree)")
            print("3) Driver Rating DB (Heap)")
            print("4) Dynamic Driver Availability (SkipList + B+Tree)")
            print("5) Nearest Driver Matching (SkipList + B+Tree)")
            print("6) Real-Time Ride Request & Assignment (SkipList + B+Tree)")
            print("7) Cancellation Handling (SkipList + B+Tree)")
            print("8) Surge Pricing Trigger (SkipList + B+Tree)")
            print("9) Ride Details / View (B+ Tree)")
            print("10) Trip Completion & Fare (NEW)")
            print("11) Driver Earnings (NEW)")
            print("12) Ride Analytics (NEW)")
            print("0) Exit")
            ch = input("Choice: ").strip()
            if ch == "1": self.user_profile()
            elif ch == "2": self.register_driver()
            elif ch == "3": self.driver_ratings_feature()
            elif ch == "4": self.go_online_offline()
            elif ch == "5": self.nearest_driver_matching()
            elif ch == "6": self.request_and_assign()
            elif ch == "7": self.cancellation_handling()
            elif ch == "8": self.surge_pricing_trigger()
            elif ch == "9": self.ride_details_view()
            elif ch == "10": self.complete_trip()
            elif ch == "11": self.driver_earnings_feature()
            elif ch == "12": self.ride_analytics()
            elif ch == "0": break
            else: print("Invalid choice.")

# -------------------------
# Run App
if __name__ == "__main__":
    app = UberAppFocused()
    app.menu()
