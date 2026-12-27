from datetime import date
import time


class ItemRecord:
    def __init__(self, item_id, name, category, description, location, item_date, item_type, status):
        self.id = int(item_id)
        self.name = str(name)
        self.category = str(category)
        self.description = str(description)
        self.location = str(location)
        self.date = str(item_date)
        self.type = str(item_type)
        self.status = str(status)

    def clone(self):
        return ItemRecord(
            self.id,
            self.name,
            self.category,
            self.description,
            self.location,
            self.date,
            self.type,
            self.status,
        )


class ClaimRecord:
    def __init__(self, claim_id, item_id, claimant_name, contact, proof, status, created_at):
        self.id = int(claim_id)
        self.item_id = int(item_id)
        self.claimant_name = str(claimant_name)
        self.contact = str(contact)
        self.proof = str(proof)
        self.status = str(status)
        self.created_at = str(created_at)


class MatchSuggestion:
    def __init__(self, item, score, reason):
        self.item = item
        self.score = score
        self.reason = reason


class SearchResult:
    def __init__(self, items, comparisons, elapsed_ms):
        self.items = items
        self.comparisons = comparisons
        self.elapsed_ms = elapsed_ms


class SortResult:
    def __init__(self, algorithm, field, items, comparisons, swaps, elapsed_ms):
        self.algorithm = algorithm
        self.field = field
        self.items = items
        self.comparisons = comparisons
        self.swaps = swaps
        self.elapsed_ms = elapsed_ms


def normalize_text(text):
    if text is None:
        return ""
    cleaned = str(text).strip().lower()
    parts = cleaned.split()
    return " ".join(parts)


def tokenize(text):
    norm = normalize_text(text)
    if not norm:
        return []
    raw_tokens = []
    current = []
    for ch in norm:
        if ch.isalnum():
            current.append(ch)
        else:
            if current:
                raw_tokens.append("".join(current))
                current = []
    if current:
        raw_tokens.append("".join(current))
    unique_tokens = []
    for tok in raw_tokens:
        if tok not in unique_tokens:
            unique_tokens.append(tok)
    return unique_tokens


def parse_iso_date(date_str):
    if not date_str:
        return None
    parts = str(date_str).strip().split("-")
    if len(parts) != 3:
        return None
    try:
        year = int(parts[0])
        month = int(parts[1])
        day = int(parts[2])
        return date(year, month, day)
    except ValueError:
        return None


class ListNode:
    def __init__(self, record):
        self.record = record
        self.next = None


class ItemLinkedList:
    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0

    def append(self, record):
        node = ListNode(record)
        if self.head is None:
            self.head = node
            self.tail = node
        else:
            self.tail.next = node
            self.tail = node
        self.size += 1
        return record

    def prepend(self, record):
        node = ListNode(record)
        if self.head is None:
            self.head = node
            self.tail = node
        else:
            node.next = self.head
            self.head = node
        self.size += 1
        return record

    def find_by_id(self, item_id):
        comparisons = 0
        current = self.head
        while current is not None:
            comparisons += 1
            if current.record.id == int(item_id):
                return current.record, comparisons
            current = current.next
        return None, comparisons

    def update(self, item_id, name, category, description, location, item_date, item_type, status):
        current = self.head
        while current is not None:
            if current.record.id == int(item_id):
                current.record.name = str(name)
                current.record.category = str(category)
                current.record.description = str(description)
                current.record.location = str(location)
                current.record.date = str(item_date)
                current.record.type = str(item_type)
                current.record.status = str(status)
                return current.record
            current = current.next
        return None

    def delete(self, item_id):
        prev = None
        current = self.head
        target_id = int(item_id)
        while current is not None:
            if current.record.id == target_id:
                if prev is None:
                    self.head = current.next
                else:
                    prev.next = current.next
                if current == self.tail:
                    self.tail = prev
                self.size -= 1
                return current.record
            prev = current
            current = current.next
        return None

    def to_list(self):
        result = []
        current = self.head
        while current is not None:
            result.append(current.record)
            current = current.next
        return result

    def length(self):
        return self.size

    def clear(self):
        self.head = None
        self.tail = None
        self.size = 0


class HashEntry:
    def __init__(self, key, value, next_entry=None):
        self.key = key
        self.value = value
        self.next = next_entry


class HashTable:
    def __init__(self, initial_capacity=53):
        self.capacity = initial_capacity
        self.buckets = [None] * self.capacity
        self.size = 0

    def _hash(self, key, cap=None):
        target_cap = cap if cap is not None else self.capacity
        if isinstance(key, int):
            h = (key * 2654435761) & 0x7FFFFFFF
            return h % target_cap
        text = str(key)
        h = 0
        for ch in text:
            h = (h * 31 + ord(ch)) & 0x7FFFFFFF
        return h % target_cap

    def _rehash(self):
        old_buckets = self.buckets
        self.capacity = self.capacity * 2 + 1
        self.buckets = [None] * self.capacity
        self.size = 0
        for head in old_buckets:
            current = head
            while current is not None:
                self.put(current.key, current.value)
                current = current.next

    def put(self, key, value):
        if (self.size + 1) * 4 >= self.capacity * 3:
            self._rehash()
        idx = self._hash(key)
        current = self.buckets[idx]
        while current is not None:
            if current.key == key:
                current.value = value
                return
            current = current.next
        new_entry = HashEntry(key, value, self.buckets[idx])
        self.buckets[idx] = new_entry
        self.size += 1

    def get(self, key):
        idx = self._hash(key)
        current = self.buckets[idx]
        comparisons = 0
        while current is not None:
            comparisons += 1
            if current.key == key:
                return current.value, comparisons
            current = current.next
        return None, comparisons

    def delete(self, key):
        idx = self._hash(key)
        prev = None
        current = self.buckets[idx]
        comparisons = 0
        while current is not None:
            comparisons += 1
            if current.key == key:
                if prev is None:
                    self.buckets[idx] = current.next
                else:
                    prev.next = current.next
                self.size -= 1
                return True, comparisons
            prev = current
            current = current.next
        return False, comparisons

    def append_to_bucket_list(self, key, record):
        existing, _ = self.get(key)
        if existing is None:
            self.put(key, [record])
        else:
            for i in range(len(existing)):
                if existing[i].id == record.id:
                    existing[i] = record
                    return
            existing.append(record)

    def remove_from_bucket_list(self, key, item_id):
        existing, _ = self.get(key)
        if existing is None:
            return False
        target_id = int(item_id)
        new_items = []
        removed = False
        for rec in existing:
            if rec.id == target_id:
                removed = True
            else:
                new_items.append(rec)
        if not removed:
            return False
        if len(new_items) == 0:
            self.delete(key)
        else:
            self.put(key, new_items)
        return True

    def collision_count(self):
        collisions = 0
        for head in self.buckets:
            chain_len = 0
            current = head
            while current is not None:
                chain_len += 1
                current = current.next
            if chain_len > 1:
                collisions += chain_len - 1
        return collisions

    def bucket_stats(self):
        non_empty = 0
        max_chain = 0
        for head in self.buckets:
            chain_len = 0
            current = head
            while current is not None:
                chain_len += 1
                current = current.next
            if chain_len > 0:
                non_empty += 1
                if chain_len > max_chain:
                    max_chain = chain_len
        return self.size, self.capacity, non_empty, self.collision_count(), max_chain

    def clear(self):
        self.buckets = [None] * self.capacity
        self.size = 0


def linear_search(items_or_list, query, field="all"):
    start = time.perf_counter()
    norm_q = normalize_text(query)
    if isinstance(items_or_list, ItemLinkedList):
        items = items_or_list.to_list()
    else:
        items = items_or_list
    matches = []
    comparisons = 0
    if not norm_q:
        elapsed = (time.perf_counter() - start) * 1000.0
        return SearchResult(list(items), 0, elapsed)
    for rec in items:
        matched = False
        if field == "name":
            comparisons += 1
            if norm_q in normalize_text(rec.name):
                matched = True
        elif field == "category":
            comparisons += 1
            if norm_q in normalize_text(rec.category):
                matched = True
        else:
            comparisons += 1
            if norm_q in normalize_text(rec.name):
                matched = True
            else:
                comparisons += 1
                if norm_q in normalize_text(rec.category):
                    matched = True
        if matched:
            matches.append(rec)
    elapsed = (time.perf_counter() - start) * 1000.0
    return SearchResult(matches, comparisons, elapsed)


def _compare_records(a, b, field):
    if field == "date":
        ka = a.date
        kb = b.date
    else:
        ka = normalize_text(a.name)
        kb = normalize_text(b.name)
    if ka < kb:
        return -1
    if ka > kb:
        return 1
    if a.id < b.id:
        return -1
    if a.id > b.id:
        return 1
    return 0


def _should_swap(a, b, field, reverse):
    cmp_val = _compare_records(a, b, field)
    if reverse:
        return cmp_val < 0
    return cmp_val > 0


def bubble_sort(items, field="name", reverse=False):
    start = time.perf_counter()
    arr = []
    for item in items:
        arr.append(item)
    n = len(arr)
    comparisons = 0
    swaps = 0
    for i in range(n):
        swapped = False
        for j in range(0, n - i - 1):
            comparisons += 1
            if _should_swap(arr[j], arr[j + 1], field, reverse):
                temp = arr[j]
                arr[j] = arr[j + 1]
                arr[j + 1] = temp
                swaps += 1
                swapped = True
        if not swapped:
            break
    elapsed = (time.perf_counter() - start) * 1000.0
    return SortResult("Bubble Sort", field, arr, comparisons, swaps, elapsed)


def insertion_sort(items, field="name", reverse=False):
    start = time.perf_counter()
    arr = []
    for item in items:
        arr.append(item)
    n = len(arr)
    comparisons = 0
    shifts = 0
    for i in range(1, n):
        key_item = arr[i]
        j = i - 1
        while j >= 0:
            comparisons += 1
            if _should_swap(arr[j], key_item, field, reverse):
                arr[j + 1] = arr[j]
                shifts += 1
                j -= 1
            else:
                break
        arr[j + 1] = key_item
    elapsed = (time.perf_counter() - start) * 1000.0
    return SortResult("Insertion Sort", field, arr, comparisons, shifts, elapsed)


def sort_suggestions_desc(suggestions):
    arr = []
    for s in suggestions:
        arr.append(s)
    n = len(arr)
    for i in range(1, n):
        key_item = arr[i]
        j = i - 1
        while j >= 0:
            move = False
            if arr[j].score < key_item.score:
                move = True
            elif arr[j].score == key_item.score and arr[j].item.date < key_item.item.date:
                move = True
            if move:
                arr[j + 1] = arr[j]
                j -= 1
            else:
                break
        arr[j + 1] = key_item
    return arr


def suggest_matches(lost_item, category_index):
    start = time.perf_counter()
    if lost_item is None or lost_item.type != "lost":
        return [], 0, 0.0
    cat_key = normalize_text(lost_item.category)
    candidates, comparisons = category_index.get(cat_key)
    if not candidates:
        elapsed = (time.perf_counter() - start) * 1000.0
        return [], comparisons, elapsed
    lost_name_norm = normalize_text(lost_item.name)
    lost_name_tokens = tokenize(lost_item.name)
    lost_loc_norm = normalize_text(lost_item.location)
    lost_loc_tokens = tokenize(lost_item.location)
    lost_date = parse_iso_date(lost_item.date)
    suggestions = []
    for candidate in candidates:
        comparisons += 1
        if candidate.type != "found" or candidate.status != "open":
            continue
        score = 0
        reasons = []
        cand_name_norm = normalize_text(candidate.name)
        cand_name_tokens = tokenize(candidate.name)
        name_points = 0
        if lost_name_norm and cand_name_norm and lost_name_norm == cand_name_norm:
            name_points = 50
            reasons.append("Exact name match (" + candidate.name + ")")
        elif lost_name_norm and cand_name_norm and (lost_name_norm in cand_name_norm or cand_name_norm in lost_name_norm):
            name_points = 35
            reasons.append("Partial name match (" + candidate.name + ")")
        else:
            shared = 0
            for tok in lost_name_tokens:
                if tok in cand_name_tokens:
                    shared += 1
            if shared > 0:
                max_len = len(lost_name_tokens) if len(lost_name_tokens) >= len(cand_name_tokens) else len(cand_name_tokens)
                name_points = (shared * 40) // max_len
                if name_points > 0:
                    reasons.append("Shared name keywords (" + str(shared) + ")")
        score += name_points
        cand_loc_norm = normalize_text(candidate.location)
        cand_loc_tokens = tokenize(candidate.location)
        if lost_loc_norm and cand_loc_norm and lost_loc_norm == cand_loc_norm:
            score += 30
            reasons.append("Same location (" + candidate.location + ")")
        else:
            loc_shared = 0
            for tok in lost_loc_tokens:
                if tok in cand_loc_tokens:
                    loc_shared += 1
            if loc_shared > 0:
                score += 15
                reasons.append("Nearby/similar location (" + candidate.location + ")")
        cand_date = parse_iso_date(candidate.date)
        if lost_date is not None and cand_date is not None:
            delta_days = (cand_date - lost_date).days
            if delta_days == 0:
                score += 20
                reasons.append("Same date (" + candidate.date + ")")
            elif 0 < delta_days <= 3:
                score += 18
                reasons.append("Found " + str(delta_days) + " day(s) after lost date")
            elif 3 < delta_days <= 14:
                score += 12
                reasons.append("Found " + str(delta_days) + " days after lost date")
            elif -7 <= delta_days < 0:
                score += 8
                reasons.append("Reported within 7 days (" + candidate.date + ")")
            elif -30 <= delta_days <= 30:
                score += 4
                reasons.append("Reported within 30 days (" + candidate.date + ")")
        if name_points > 0 and score >= 20:
            reason_text = "; ".join(reasons) if reasons else "Same category (" + candidate.category + ")"
            suggestions.append(MatchSuggestion(candidate, score, reason_text))
        elif name_points == 0 and score >= 45:
            reason_text = "; ".join(reasons)
            suggestions.append(MatchSuggestion(candidate, score, reason_text))
    sorted_suggestions = sort_suggestions_desc(suggestions)
    elapsed = (time.perf_counter() - start) * 1000.0
    return sorted_suggestions, comparisons, elapsed


class StackNode:
    def __init__(self, record, next_node=None):
        self.record = record
        self.next = next_node


class UndoStack:
    def __init__(self):
        self.top = None
        self.size = 0

    def push(self, record):
        node = StackNode(record, self.top)
        self.top = node
        self.size += 1

    def pop(self):
        if self.top is None:
            return None
        node = self.top
        self.top = node.next
        self.size -= 1
        return node.record

    def peek(self):
        if self.top is None:
            return None
        return self.top.record

    def is_empty(self):
        return self.top is None

    def length(self):
        return self.size

    def to_list(self):
        result = []
        current = self.top
        while current is not None:
            result.append(current.record)
            current = current.next
        return result

    def clear(self):
        self.top = None
        self.size = 0


class QueueNode:
    def __init__(self, claim):
        self.claim = claim
        self.next = None


class ClaimQueue:
    def __init__(self):
        self.front = None
        self.rear = None
        self.size = 0

    def enqueue(self, claim):
        node = QueueNode(claim)
        if self.rear is None:
            self.front = node
            self.rear = node
        else:
            self.rear.next = node
            self.rear = node
        self.size += 1

    def dequeue(self):
        if self.front is None:
            return None
        node = self.front
        self.front = node.next
        if self.front is None:
            self.rear = None
        self.size -= 1
        return node.claim

    def peek(self):
        if self.front is None:
            return None
        return self.front.claim

    def is_empty(self):
        return self.front is None

    def length(self):
        return self.size

    def to_list(self):
        result = []
        current = self.front
        while current is not None:
            result.append(current.claim)
            current = current.next
        return result

    def clear(self):
        self.front = None
        self.rear = None
        self.size = 0


class CampusFindEngine:
    def __init__(self):
        self.records = ItemLinkedList()
        self.id_index = HashTable(101)
        self.name_index = HashTable(101)
        self.category_index = HashTable(53)
        self.undo_stack = UndoStack()
        self.claim_queue = ClaimQueue()

    def clear_all(self):
        self.records.clear()
        self.id_index.clear()
        self.name_index.clear()
        self.category_index.clear()
        self.undo_stack.clear()
        self.claim_queue.clear()

    def _index_record(self, record):
        self.id_index.put(record.id, record)
        self.name_index.append_to_bucket_list(normalize_text(record.name), record)
        if record.type == "found" and record.status == "open":
            self.category_index.append_to_bucket_list(normalize_text(record.category), record)

    def _unindex_record(self, record):
        self.id_index.delete(record.id)
        self.name_index.remove_from_bucket_list(normalize_text(record.name), record.id)
        self.category_index.remove_from_bucket_list(normalize_text(record.category), record.id)

    def add_record(self, record):
        self.records.append(record)
        self._index_record(record)
        return record

    def update_record(self, item_id, name, category, description, location, item_date, item_type, status):
        existing, _ = self.id_index.get(int(item_id))
        if existing is None:
            return None
        old_snapshot = existing.clone()
        self._unindex_record(old_snapshot)
        updated = self.records.update(
            item_id, name, category, description, location, item_date, item_type, status
        )
        if updated is not None:
            self._index_record(updated)
        return updated

    def delete_record(self, item_id):
        removed = self.records.delete(item_id)
        if removed is None:
            return None
        self._unindex_record(removed)
        self.undo_stack.push(removed)
        return removed

    def undo_delete(self):
        restored = self.undo_stack.pop()
        if restored is None:
            return None
        self.records.append(restored)
        self._index_record(restored)
        return restored

    def get_by_id(self, item_id):
        return self.id_index.get(int(item_id))

    def get_by_normalized_name(self, name):
        norm = normalize_text(name)
        records, comparisons = self.name_index.get(norm)
        if records is None:
            return [], comparisons
        return list(records), comparisons

    def search_linear(self, query, field="all"):
        return linear_search(self.records, query, field)

    def compare_sorts(self, field="name", reverse=False):
        snapshot = self.records.to_list()
        bubble_res = bubble_sort(snapshot, field=field, reverse=reverse)
        insertion_res = insertion_sort(snapshot, field=field, reverse=reverse)
        return bubble_res, insertion_res

    def get_matches_for_lost_item(self, item_id):
        lost_item, id_cmp = self.get_by_id(item_id)
        if lost_item is None or lost_item.type != "lost":
            return [], id_cmp, 0.0
        suggestions, match_cmp, elapsed = suggest_matches(lost_item, self.category_index)
        return suggestions, id_cmp + match_cmp, elapsed

    def enqueue_claim(self, claim):
        self.claim_queue.enqueue(claim)
        return claim

    def process_next_claim(self, decision):
        claim = self.claim_queue.dequeue()
        if claim is None:
            return None, None
        if decision == "approve":
            claim.status = "approved"
            item, _ = self.get_by_id(claim.item_id)
            if item is not None:
                self.update_record(
                    item.id,
                    item.name,
                    item.category,
                    item.description,
                    item.location,
                    item.date,
                    item.type,
                    "returned",
                )
            return claim, item
        claim.status = "rejected"
        item, _ = self.get_by_id(claim.item_id)
        return claim, item
