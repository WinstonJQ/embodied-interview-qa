# 卷八 · 代码题与系统设计

收录常见算法代码题，以及训练流程、推理服务和机器人系统的设计题。

共 40 道问答，其中 30 道手撕题。

[返回主册](../index.html)

---

## 算法代码题

<details class="qa qa-handcoding" id="q01">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×30</span> <b>Q01</b> · LC3 无重复字符的最长子串</summary>

**考察点**：维护一个没有重复字符的窗口。记下每个字符最后出现的位置；遇到窗口内的重复字符时，把左边界移到旧位置的下一格。

**实现**：

```python
def length_of_longest_substring(s):
    last = {}      # 字符 -> 最后出现下标
    l, ans = 0, 0
    for r, c in enumerate(s):
        # 关键：max(l, last[c]+1)；last[c] 可能已在窗口外，l 不能回退
        if c in last and last[c] >= l:
            l = last[c] + 1
        last[c] = r
        ans = max(ans, r - l + 1)
    return ans
```

**易错**：例如处理 abba 的最后一个 a 时，上一次的 a 已在窗口外。此时左边界要留在原处，否则会把重复的 b 算进去。

</details>

<details class="qa qa-handcoding" id="q02">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×25</span> <b>Q02</b> · LC206 反转链表</summary>

**考察点**：迭代反转时，同时记住前一个、当前和下一个节点，只需常数额外空间。递归写法更短，但调用栈最长有 n 层。

**实现**：

```python
def reverse_list(head):
    prev, cur = None, head
    while cur:
        nxt = cur.next      # 先存下一节点，否则反转后丢失
        cur.next = prev     # 反转当前节点指针
        prev, cur = cur, nxt
    return prev             # prev 为新头

def reverse_recursive(head):
    if not head or not head.next:  # 空或单节点直接返回（base case）
        return head
    new_head = reverse_recursive(head.next)
    head.next.next = head   # 让下一节点指回当前
    head.next = None        # 断尾防成环
    return new_head
```

**易错**：忘 `head.next=None` 致成环；指针顺序错（先改 next 再保存致丢失）；递归 base case 漏判 head 空。

</details>

<details class="qa qa-handcoding" id="q03">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×20</span> <b>Q03</b> · LC15 三数之和</summary>

**考察点**：先排序，依次固定第一个数，再用一左一右两个指针找另外两个数。每次找到一组解，都要跳过相同的取值。

**实现**：

```python
def three_sum(nums):
    nums.sort()
    n, res = len(nums), []
    for i in range(n - 2):
        if nums[i] > 0:
            break                       # 已排序，最小值>0 不可能和为 0
        if i > 0 and nums[i] == nums[i - 1]:
            continue                    # ① i 去重：跳过相同首元素
        l, r = i + 1, n - 1
        while l < r:
            s = nums[i] + nums[l] + nums[r]
            if s == 0:
                res.append([nums[i], nums[l], nums[r]])
                # ②③ l/r 同时去重
                while l < r and nums[l] == nums[l + 1]: l += 1
                while l < r and nums[r] == nums[r - 1]: r -= 1
                l += 1; r -= 1          # 此处两侧都向内移动，跳过已记录的组合
            elif s < 0:
                l += 1
            else:
                r -= 1
    return res
```

**易错**：忘排序；只对 `i` 去重；命中后要跳过重复值；只移动一侧也能推进，但去重逻辑必须与之配套；当首数大于零时可以提前结束，这一步只影响效率。

</details>

<details class="qa qa-handcoding" id="q04">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×18</span> <b>Q04</b> · LC146 LRU 缓存机制</summary>

**考察点**：哈希表用来按键查找节点，双向链表用来维护访问顺序。每次读写都把节点移到最近访问的一端，满了就删除另一端的节点。

**实现**：

```python
from collections import OrderedDict

class LRUCache:
    def __init__(self, capacity):
        self.cap = capacity
        self.cache = OrderedDict()  # 内置双向链表，有序

    def get(self, key):
        if key not in self.cache:
            return -1
        self.cache.move_to_end(key)  # 访问后移到尾（最近用）
        return self.cache[key]

    def put(self, key, value):
        if key in self.cache:
            self.cache.move_to_end(key)
        self.cache[key] = value
        if len(self.cache) > self.cap:
            # popitem(last=False) 弹最旧；同步从哈希删（OrderedDict 一并删）
            self.cache.popitem(last=False)
```

**易错**：用单链表无法 O(1) 删中间节点；超容量后只删链表忘删哈希；`get` 已存在 key 忘 `move_to_end`。

</details>

<details class="qa qa-handcoding" id="q05">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×15</span> <b>Q05</b> · LC215 数组中第 K 个最大元素</summary>

**考察点**：小顶堆 O(n log K) vs 快选 O(n) 期望；随机选主元可以避免有序输入固定选端点的退化；本实现对大量相等元素仍可能需要平方时间，三路划分可一次跳过相等段。

**实现**：

```python
import heapq
import random

def kth_largest_heap(nums, k):
    # 小顶堆维护 top-K：堆顶就是第 K 大
    heap = []
    for x in nums:
        heapq.heappush(heap, x)
        if len(heap) > k:
            heapq.heappop(heap)
    return heap[0]

def kth_largest_quickselect(nums, k):
    # 找第 k 大 = 找第 (n-k) 小
    target = len(nums) - k

    def partition(l, r):
        pivot = random.randint(l, r)            # 随机 pivot 防排序数据 O(n²)
        nums[pivot], nums[r] = nums[r], nums[pivot]
        store = l
        for i in range(l, r):
            if nums[i] < nums[r]:
                nums[i], nums[store] = nums[store], nums[i]
                store += 1
        nums[store], nums[r] = nums[r], nums[store]
        return store

    l, r = 0, len(nums) - 1
    while True:
        p = partition(l, r)
        if p == target: return nums[p]
        elif p < target: l = p + 1
        else: r = p - 1
```

**易错**：堆方向反（求第 K 大用小顶堆，反直觉）；快选不随机 pivot 退化；维护全量堆浪费空间。

</details>

<details class="qa qa-handcoding" id="q06">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×14</span> <b>Q06</b> · LC53 最大子序和</summary>

**考察点**：每走到一个新元素，就决定是接在上一段末尾，还是从这里重新开始。状态表示以当前位置结尾的最大连续子数组和。

**实现**：

```python
def max_subarray(nums):
    # cur 必须初始化为 nums[0]，不是 0：全负数组时 0 会错
    cur = ans = nums[0]
    for i in range(1, len(nums)):
        x = nums[i]
        # 在线扩展 vs 重启：max(x, cur+x)
        # 等价于 "以 x 结尾的最大子段和"
        cur = max(x, cur + x)
        ans = max(ans, cur)
    return ans
```

**易错**：`cur=0` 在全负数组上返回 0（应 `nums[0]`）；定义记成前 i 项最大丢失子串约束；遍历从 0 而非 1 致重复计入 nums[0]。

</details>

<details class="qa qa-handcoding" id="q07">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×12</span> <b>Q07</b> · LC25 K 个一组翻转链表</summary>

**考察点**：dummy 哨兵；不足 K 个保持原序；接回时四个边界指针更新。

**实现**：

```python
def reverse_k_group(head, k):
    dummy = type(head)(0) if head else None
    if not dummy:
        return None
    dummy.next = head
    pre = dummy                          # 上一组的末尾
    while True:
        # 先看后面是否还有 K 个节点；不足 K 直接 break（题目要求保留原序）
        tail = pre
        for _ in range(k):
            tail = tail.next
            if not tail:
                return dummy.next
        nxt_group = tail.next            # 下一组起点，反转前先存
        # 反转 [pre.next, tail] 这一段
        prev, cur = nxt_group, pre.next
        while cur != nxt_group:
            tmp = cur.next
            cur.next = prev
            prev, cur = cur, tmp
        # 接回：原 head 现在是这一组的尾
        new_tail = pre.next
        pre.next = prev                  # 新头接到 pre 后
        pre = new_tail                   # pre 推进到本组末尾
```

**易错**：先数够 K 个节点再反转，不足一组的尾段要保持原序。接回链表后，下一组应从刚处理完的组尾继续。

</details>

<details class="qa qa-handcoding" id="q08">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×12</span> <b>Q08</b> · LC121 买卖股票的最佳时机</summary>

**考察点**：一次买卖；一趟扫维护历史最低 + 最大差；变体（多次买卖 / 含冷冻 / 含费）走状态机 DP。

**实现**：

```python
def max_profit(prices):
    if not prices:
        return 0
    # min_price 初始为 prices[0] 而非 inf，保证遍历从 i=1 开始时不错算
    min_price, ans = prices[0], 0
    for p in prices[1:]:
        ans = max(ans, p - min_price)   # 先更答案：不能在同一天卖出
        min_price = min(min_price, p)
    return ans
```

**易错**：把题目当多次买卖；若只返回最大利润且允许不交易，先更新最低价最多引入零利润候选，不影响答案；DP 写成 O(n²) 双重循环；空数组未判返回错。

</details>

<details class="qa qa-handcoding" id="q09">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×11</span> <b>Q09</b> · LC42 接雨水</summary>

**考察点**：双指针 O(n)/O(1) 最优；挪当前两端柱中较短的那侧（短板锁定本列水位）。

**实现**：

```python
def trap(height):
    # 双指针：比较两端当前高度；较短的一侧的水位由它那侧的 max 锁定
    l, r = 0, len(height) - 1
    lmax, rmax = 0, 0
    ans = 0
    while l < r:
        if height[l] < height[r]:
            # 左边短：左侧 max 比 height[r] 小，水位即 lmax
            lmax = max(lmax, height[l])
            ans += lmax - height[l]
            l += 1
        else:
            # 右边短或相等：水位由 rmax 锁定
            rmax = max(rmax, height[r])
            ans += rmax - height[r]
            r -= 1
    return ans
```

**易错**：挪错方向（应挪当前两端中较短那侧）；单调栈版漏减底高；预处理左右最大值版下标越界。

</details>

<details class="qa qa-handcoding" id="q10">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×11</span> <b>Q10</b> · LC102 二叉树层序遍历</summary>

**考察点**：每轮开始先记下队列中已有多少个节点，再恰好取出这么多个。遍历中新增的是下一层节点，应留到下一轮。

**实现**：

```python
from collections import deque

def level_order(root):
    if not root:
        return []                       # 漏判 None 致后续异常
    res, q = [], deque([root])
    while q:
        n = len(q)                      # 关键：固定本层数量，再分批出队
        level = []
        for _ in range(n):
            node = q.popleft()
            level.append(node.val)
            if node.left:  q.append(node.left)
            if node.right: q.append(node.right)
        res.append(level)
    return res
```

**易错**：忘 `n=len(q)` 致分层失败；`root=None` 漏判异常；用 DFS+depth 写也行但不直观。

</details>

<details class="qa qa-handcoding" id="q11">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×10</span> <b>Q11</b> · LC1 两数之和</summary>

**考察点**：一趟哈希；边查边插防自配对；返回下标非数值。

**实现**：

```python
def two_sum(nums, target):
    seen = {}                # val -> idx，已遍历过的数
    for i, x in enumerate(nums):
        need = target - x
        if need in seen:     # 先查再插：防自身和自身配对
            return [seen[need], i]
        seen[x] = i
    return []                # 题目通常保证有解
```

**易错**：先查已经遍历过的数，再记录当前数，才能避免把同一个下标用两次。题目要求返回下标，排序时要保留原始位置。

</details>

<details class="qa qa-handcoding" id="q12">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×10</span> <b>Q12</b> · LC200 岛屿数量</summary>

**考察点**：网格连通分量；DFS/BFS 任选；原地改 `'0'` 替代 visited 节省空间。

**实现**：

```python
def num_islands(grid):
    if not grid:
        return 0
    R, C = len(grid), len(grid[0])

    def dfs(r, c):
        # 边界 + 已访问/水 三道闸防越界
        if r < 0 or r >= R or c < 0 or c >= C or grid[r][c] != '1':
            return
        grid[r][c] = '0'                # 原地标记访问（题目允许改）
        dfs(r + 1, c); dfs(r - 1, c)
        dfs(r, c + 1); dfs(r, c - 1)    # 四邻居（题目是四邻居）

    count = 0
    for r in range(R):
        for c in range(C):
            if grid[r][c] == '1':
                count += 1
                dfs(r, c)
    return count
```

**易错**：递归无终止条件爆栈；八邻居（题目是四邻居）；不允许改原数组时漏 visited 数组；即使终止条件正确，长连通块也可能超过 Python 递归深度；提交时用显式栈或队列遍历。

</details>

<details class="qa qa-handcoding" id="q13">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×9</span> <b>Q13</b> · LC141 环形链表</summary>

**考察点**：快指针每次走两步，慢指针走一步。有环时两者终会相遇；没有环时快指针会先到链表末尾。

**实现**：

```python
def has_cycle(head):
    slow = fast = head
    # 边界：fast 与 fast.next 都不能为 None（fast 要走两步）
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
        if slow == fast:
            return True
    return False

def find_cycle_entry(head):
    # LC142 进阶：相遇后 slow 回 head、fast 留原地、同步走 1 步直到相遇
    slow = fast = head
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
        if slow == fast:
            slow = head
            while slow != fast:
                slow = slow.next
                fast = fast.next
            return slow
    return None
```

**易错**：边界写 `while fast.next` 漏判 `fast=None`；slow 起点写 `head.next` 同步关系乱；用 set 存访问节点占 O(n) 空间。

</details>

<details class="qa qa-handcoding" id="q14">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×8</span> <b>Q14</b> · LC560 和为 K 的子数组</summary>

**考察点**：若当前前缀和为 s，此前每出现一次 s 减 k，就有一个以当前位置结尾、和为 k 的子数组。先记录一次空前缀，才能统计从数组开头起的解。

**实现**：

```python
from collections import defaultdict

def subarray_sum(nums, k):
    # cnt[前缀和] = 出现次数；初始 cnt[0]=1 让"从头开始就等于 k"被算到
    cnt = defaultdict(int)
    cnt[0] = 1
    s = ans = 0
    for x in nums:
        s += x
        # 先查再插：避免 k=0 时把当前前缀和自身配对，误计空子数组
        ans += cnt[s - k]
        cnt[s] += 1
    return ans
```

**易错**：含负数用滑窗（窗口和非单调）；漏 `cnt[0]=1` 致全数组和为 k 时漏算；先插再查自配对。

</details>

<details class="qa qa-handcoding" id="q15">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×8</span> <b>Q15</b> · LC236 二叉树最近公共祖先</summary>

**考察点**：递归后序；子树仅含一个目标时返回该节点，两个都含时返回最近公共祖先，都没有时返回空。若左右子树各找到一个目标，当前节点就是答案。

**实现**：

```python
def lowest_common_ancestor(root, p, q):
    # base case：root=None 或 root 就是 p/q，直接返回
    if not root or root == p or root == q:
        return root
    left = lowest_common_ancestor(root.left, p, q)
    right = lowest_common_ancestor(root.right, p, q)
    # 左右子树都找到目标 → root 是 LCA
    if left and right:
        return root
    # 否则返回非空那侧（携带 p 或 q 的子树或 LCA 本身）
    return left if left else right
```

**易错**：返回值用 bool 而非节点丢信息；BST 题（LC235）可用大小关系沿一条路径查找，耗时 O(h)，树平衡时为 O(log n)，普通树不行；漏 `root==p or root==q` 早返回。

</details>

<details class="qa qa-handcoding" id="q16">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×8</span> <b>Q16</b> · LC20 有效的括号</summary>

**考察点**：栈匹配；用 dict 存右→左配对；结束栈空才合法。

**实现**：

```python
def is_valid(s):
    pair = {')': '(', ']': '[', '}': '{'}
    stack = []
    for c in s:
        if c in pair:
            # 遇右括号：栈空或顶不匹配都失败
            if not stack or stack[-1] != pair[c]:
                return False
            stack.pop()
        else:
            stack.append(c)             # 左括号入栈
    return not stack                    # 结束时必须栈空
```

**易错**：遇到右括号先检查栈是否为空，再核对括号类型。仅分别计数无法判断嵌套顺序，例如 ([)] 中每类括号数量都相等，但匹配错误。

</details>

<details class="qa qa-handcoding" id="q17">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×8</span> <b>Q17</b> · LC239 滑动窗口最大值</summary>

**考察点**：单调递减队列；存下标便于判断元素是否过期。每个下标最多入队、出队各一次，总时间为 O(n)。

**实现**：

```python
from collections import deque

def max_sliding_window(nums, k):
    dq = deque()                        # 存下标，对应值单调递减
    res = []
    for i, x in enumerate(nums):
        # 队头超出窗口：i - k + 1 是窗口左端
        if dq and dq[0] < i - k + 1:
            dq.popleft()
        # 维护单调递减：尾部小于 x 的全弹
        while dq and nums[dq[-1]] < x:
            dq.pop()
        dq.append(i)
        # i 到达 k-1 才形成第一个完整窗口
        if i >= k - 1:
            res.append(nums[dq[0]])
    return res
```

**易错**：本实现按下标判过期；存值也可行，但须保留重复值，并在出窗值等于队首时弹出一个；窗口左端 `i-k+1` 算错；首次取答案的边界条件 `i>=k-1` 写成 `i>=k`。

</details>

<details class="qa qa-handcoding" id="q18">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×7</span> <b>Q18</b> · LC155 最小栈</summary>

**考察点**：辅助栈与主栈**同步** push/pop（若采用稀疏辅助栈，遇到相同最小值也要入栈或计数，出栈时按值同步）；`getMin` O(1)。

**实现**：

```python
class MinStack:
    def __init__(self):
        self.stack = []
        self.min_stack = []             # 与 stack 同步，存历史最小

    def push(self, x):
        self.stack.append(x)
        # 关键：辅助栈每次都压，压的是 min(top, x)；这样 pop 才同步
        m = x if not self.min_stack else min(self.min_stack[-1], x)
        self.min_stack.append(m)

    def pop(self):
        self.stack.pop()
        self.min_stack.pop()            # 同步 pop

    def top(self):
        return self.stack[-1]

    def getMin(self):
        return self.min_stack[-1]       # O(1)
```

**易错**：辅助栈仅在 `x` 更小时压 → pop 时不同步；`getMin` 用 `min(stack)` 退化 O(n)；忘判空栈。

</details>

<details class="qa qa-handcoding" id="q19">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×7</span> <b>Q19</b> · LC56 合并区间</summary>

**考察点**：按起点排序 + 一次扫描；端点相接（`s<=ce`）也算合并。

**实现**：

```python
def merge(intervals):
    if not intervals:
        return []
    intervals.sort(key=lambda x: x[0])  # 按起点排序
    res = [intervals[0][:]]
    for s, e in intervals[1:]:
        # 端点相接也算合并（用 <= 不是 <）
        if s <= res[-1][1]:
            res[-1][1] = max(res[-1][1], e)
        else:
            res.append([s, e])
    return res
```

**易错**：闭区间在端点相接时也要合并。更新右端点时取两者中的较大值，否则完全包含在旧区间内的新区间反而会把结果缩短。

</details>

<details class="qa qa-handcoding" id="q20">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×7</span> <b>Q20</b> · LC23 合并 K 个升序链表</summary>

**考察点**：小顶堆 O(N log K)；堆元素加 `idx` tie-break 防比较 `node` 报错；分治也行。

**实现**：

```python
import heapq

def merge_k_lists(lists):
    # 寻找任一非空节点拿到节点类型，构造 dummy；只看 lists[0] 会漏 [None, node] 情况
    sample = next((h for h in lists if h), None)
    if sample is None:
        return None
    dummy = type(sample)(0)
    heap = []
    # 所有头节点入堆；(val, idx, node)：idx 是 tie-break 防 val 相同时比较 node 报错
    for i, head in enumerate(lists):
        if head:
            heapq.heappush(heap, (head.val, i, head))
    cur = dummy
    counter = len(lists)
    while heap:
        val, _, node = heapq.heappop(heap)
        cur.next = node
        cur = node
        if node.next:
            heapq.heappush(heap, (node.next.val, counter, node.next))
            counter += 1
    return dummy.next
```

**易错**：堆元素 `(val, node)` val 相等时比较 node 报 TypeError；直接 K 路合并 O(N·K) 而非 O(N log K)；分治区间边界算错。

</details>

<details class="qa qa-handcoding" id="q21">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×7</span> <b>Q21</b> · LC300 最长递增子序列</summary>

**考察点**：按长度维护递增子序列能达到的最小末尾值。读到新数时用二分查找更新对应位置，最终表长就是最长递增子序列的长度。

**实现**：

```python
import bisect

def length_of_lis(nums):
    # tails[k] = 所有长度 k+1 LIS 中末尾的最小值；自然单调递增
    tails = []
    for x in nums:
        # 严格递增用 bisect_left（替换第一个 >= x 的位置）
        # 若题目要求非严格递增则用 bisect_right
        i = bisect.bisect_left(tails, x)
        if i == len(tails):
            tails.append(x)             # x 比所有尾部都大，扩展长度
        else:
            tails[i] = x                # 否则更新让该长度的尾部更小
    return len(tails)

def length_of_lis_dp(nums):
    # O(n²) 经典 DP，便于讲解
    if not nums:
        return 0
    dp = [1] * len(nums)                # 每个元素自己就是长度 1
    for i in range(len(nums)):
        for j in range(i):
            if nums[j] < nums[i]:
                dp[i] = max(dp[i], dp[j] + 1)
    return max(dp)
```

**易错**：把 `tails` 直接当 LIS 输出（错；只长度对）；严格/非严格用错 `bisect_left/right`；DP 初值漏 1 致全 0。

</details>

<details class="qa qa-handcoding" id="q22">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×6</span> <b>Q22</b> · LC994 腐烂的橘子</summary>

**考察点**：多源 BFS（所有腐烂橘子同时入队）；初始层不计时间；`fresh>0` 返回 -1。

**实现**：

```python
from collections import deque

def oranges_rotting(grid):
    R, C = len(grid), len(grid[0])
    q = deque()
    fresh = 0
    # 多源 BFS：所有腐烂橘子先入队
    for r in range(R):
        for c in range(C):
            if grid[r][c] == 2:
                q.append((r, c))
            elif grid[r][c] == 1:
                fresh += 1
    if fresh == 0:
        return 0                        # 没新鲜橘子直接 0 分钟
    minutes = 0
    while q and fresh > 0:
        for _ in range(len(q)):
            r, c = q.popleft()
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < R and 0 <= nc < C and grid[nr][nc] == 1:
                    grid[nr][nc] = 2    # 标记腐烂
                    fresh -= 1
                    q.append((nr, nc))
        minutes += 1                    # 一轮 BFS 后才 +1（初始层不计）
    return minutes if fresh == 0 else -1
```

**易错**：把所有初始腐烂的橘子同时入队，每扩散一层才过一分钟。若一开始没有新鲜橘子，答案是零；队列耗尽后仍有新鲜橘子则返回负一。

</details>

<details class="qa qa-handcoding" id="q23">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×6</span> <b>Q23</b> · LC32 最长有效括号</summary>

**考察点**：栈底放 `-1` 哨兵，`i - stack[-1]` 算长度；'(' 入栈、')' 弹栈后栈空则用 `i` 作新哨兵。

**实现**：

```python
def longest_valid_parentheses(s):
    stack = [-1]                        # 哨兵：例如 "()" 在 i=1 处弹出后，长度 = 1-(-1)=2 正确
    ans = 0
    for i, c in enumerate(s):
        if c == '(':
            stack.append(i)
        else:                           # ')'
            stack.pop()
            if not stack:
                # 栈空说明当前 ')' 多余，用 i 作新哨兵
                stack.append(i)
            else:
                # 当前合法段长度 = i - 上一未匹配位置
                ans = max(ans, i - stack[-1])
    return ans
```

**易错**：忘哨兵 `-1` 致首段长度算错；')' 弹栈后忘判空致后续算法挂；只做一次单向计数可能漏解；正反各扫一遍的双计数方案也能求解。

</details>

<details class="qa qa-handcoding" id="q24">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×6</span> <b>Q24</b> · LC72 编辑距离</summary>

**考察点**：二维 DP；三种操作（删 / 增 / 改）对应 `dp[i-1][j]`、`dp[i][j-1]`、`dp[i-1][j-1]`；边界 `dp[0][j]=j、dp[i][0]=i`。

**实现**：

```python
def min_distance(word1, word2):
    m, n = len(word1), len(word2)
    # dp[i][j] = word1[:i] -> word2[:j] 的最少操作数
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m + 1):
        dp[i][0] = i                    # 删 i 个变空串
    for j in range(n + 1):
        dp[0][j] = j                    # 插 j 个变 word2[:j]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if word1[i - 1] == word2[j - 1]:
                dp[i][j] = dp[i - 1][j - 1]
            else:
                # 删 word1[i-1] / 在 word1 插 word2[j-1] / 改字符
                dp[i][j] = 1 + min(dp[i - 1][j], dp[i][j - 1], dp[i - 1][j - 1])
    return dp[m][n]
```

**易错**：下标 1 偏移（`word1[i-1]`）；`min` 三项漏一项；空间优化时左上角 `dp[i-1][j-1]` 被覆盖前忘暂存。

</details>

<details class="qa qa-handcoding" id="q25">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×6</span> <b>Q25</b> · LC5 最长回文子串</summary>

**考察点**：中心扩展 O(n²)；每个位置同时考虑奇中心（i,i）与偶中心（i,i+1）。

**实现**：

```python
def longest_palindrome(s):
    if not s:
        return ""

    def expand(l, r):
        # 从中心向两侧扩展，返回最长回文的 (start, length)
        while l >= 0 and r < len(s) and s[l] == s[r]:
            l -= 1; r += 1
        return l + 1, r - l - 1         # 退出时 l/r 已越过端点

    start, max_len = 0, 1
    for i in range(len(s)):
        s1, l1 = expand(i, i)           # 奇中心
        s2, l2 = expand(i, i + 1)       # 偶中心（必算，不能漏）
        if l1 > max_len:
            start, max_len = s1, l1
        if l2 > max_len:
            start, max_len = s2, l2
    return s[start:start + max_len]
```

**易错**：只算奇中心漏偶；扩展时未判 `l>=0 and r<n` 越界；返回时起点/长度计算错误。

</details>

<details class="qa qa-handcoding" id="q26">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×6</span> <b>Q26</b> · LC46 全排列</summary>

**考察点**：每次选一个尚未使用的元素放到当前位置，然后递归填下一位。返回时要撤销选择，完整排列入结果集时要复制当前路径。

**实现**：

```python
def permute(nums):
    n = len(nums)
    res = []
    used = [False] * n
    path = []

    def dfs():
        if len(path) == n:
            res.append(path[:])         # 收集时必须拷贝快照
            return
        for i in range(n):
            if used[i]:
                continue
            # 做选择
            used[i] = True
            path.append(nums[i])
            dfs()
            # 撤销选择（成对出现）
            path.pop()
            used[i] = False

    dfs()
    return res
```

**易错**：收集 `res.append(path)` 而非 `path[:]` 致引用共享被改污染；忘撤销 `used[i]=False`；LC47 去重时条件方向反（应在 `not used[i-1]` 时跳过同层重复枝）。

</details>

<details class="qa qa-handcoding" id="q27">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×6</span> <b>Q27</b> · LC19 删除链表倒数第 N 个节点</summary>

**考察点**：在头节点前放一个哨兵，让快指针先走 n 步，再让两个指针同步前进。快指针到尾节点时，慢指针正好停在待删节点之前。

**实现**：

```python
def remove_nth_from_end(head, n):
    # dummy 解决"待删的是头节点"的边界
    dummy = type(head)(0)
    dummy.next = head
    slow = fast = dummy
    # fast 先走 n 步；之后 slow 与 fast 同步走到 fast.next 为 None
    # 此时 slow 恰好在待删节点的前一个
    for _ in range(n):
        fast = fast.next
    while fast.next:
        slow = slow.next
        fast = fast.next
    slow.next = slow.next.next          # 跳过待删节点
    return dummy.next
```

**易错**：不用 dummy 时删 head 失败；`fast` 走 n+1 步致 slow 停错位（取决于循环写法）；`fast.next` 判空写成 `fast` 致越界。

</details>

<details class="qa qa-handcoding" id="q28">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×5</span> <b>Q28</b> · LC22 括号生成</summary>

**考察点**：回溯剪枝；`left<n` 才加 '('、`right<left` 才加 ')'；两 if 都要尝试（不是 elif）。

**实现**：

```python
def generate_parenthesis(n):
    res = []

    def dfs(path, left, right):
        if len(path) == 2 * n:
            res.append(''.join(path))
            return
        if left < n:                    # 还能加左括号
            path.append('(')
            dfs(path, left + 1, right)
            path.pop()
        if right < left:                # 关键：right<left 才合法（不是 <=）
            path.append(')')
            dfs(path, left, right + 1)
            path.pop()

    dfs([], 0, 0)
    return res
```

**易错**：剪枝写 `right<=left` 致 `())` 类非法解漏过；用 `elif` 替代两 if 致漏解；忘 `path.pop` 回溯。

</details>

<details class="qa qa-handcoding" id="q29">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×5</span> <b>Q29</b> · LC1143 最长公共子序列</summary>

**考察点**：二维 DP；子序列（可不连续）与子串（必连续）转移区别：子串错位时 `dp[i][j]=0`，子序列取 `max(dp[i-1][j], dp[i][j-1])`。

**实现**：

```python
def longest_common_subsequence(text1, text2):
    m, n = len(text1), len(text2)
    # dp[i][j] = text1[:i] 与 text2[:j] 的 LCS 长度
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if text1[i - 1] == text2[j - 1]:
                # 字符匹配：继承左上 + 1
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                # 不匹配：放弃 text1[i-1] 或 text2[j-1]，取大
                # 注意：子串（非子序列）这里应是 0，转移方式完全不同
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    return dp[m][n]
```

**易错**：与最长公共子串混淆（子串错位清零）；下标 1 偏移；`max` 漏一项。

</details>

<details class="qa qa-handcoding" id="q30">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×4</span> <b>Q30</b> · LC169 多数元素</summary>

**考察点**：Boyer-Moore 投票；多数元素（出现 > n/2）必能胜出；O(n)/O(1)。

**实现**：

```python
def majority_element(nums):
    # cand: 当前候选；count: 净计数
    cand, count = None, 0
    for x in nums:
        if count == 0:
            cand = x                    # 重置候选
            count = 1
        elif x == cand:
            count += 1
        else:
            count -= 1                  # 互相抵消
    # 题目保证存在多数元素；不保证时再扫一遍验证 count(cand) > n/2
    return cand
```

**易错**：把多数元素当出现最多（不一定 >n/2）；`count=0` 时不重置 `cand` 致结果错；LC229（>n/3）需要两个候选。

</details>

---

## ML 系统设计

<details class="qa" id="q31">
<summary><span class="lv lv-l3">L3</span> <span class="freq" title="旧版记录5次，面经依据未核">历史频次·待核</span> <b>Q31</b> · 怎样设计一套覆盖数据采集、训练和部署的 VLA 流程？</summary>

**答**：先确认本体、任务分布、数据规模、硬件与验收条件。数据层保留轨迹、标定、时间戳、动作单位和版本，按场景/任务隔离训练与评测；训练层先建立可复现基线，再据实测显存与吞吐选择微调、分布式和恢复方案；部署层校验接口与时延，管理模型/数据/配置版本，分阶段上线并保留遥测、失败回流和回滚。

**易错**：参数量不能单独决定必须用 FSDP，vLLM 也不直接适配任意 VLA 动作头；多工厂部署还需处理环境差异、版本一致性和运维成本。

**题源补证**：[2026-09-24 原始面经](https://www.1point3acres.com/bbs/thread-1190520-1-1.html)：作者自述前一周参加西雅图匿名具身初创 MLE 面试，要求设计数据、训练与部署流程并考虑 50 家工厂。是相近的系统场景，原问未指定 VLA；仅一份经历，不证明本题旧版“5次”记录，也不支持把本文各实现细节称为原问。

**参考资料**：[OpenVLA 原论文](https://arxiv.org/html/2406.09246)、[TorchData StatefulDataLoader](https://github.com/meta-pytorch/data/blob/main/torchdata/stateful_dataloader/README.md)。技术资料核答案，不证明面试频次。

</details>

<details class="qa" id="q32">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×4</span> <b>Q32</b> · 多台机器人共用一个 VLA 推理服务，怎样安排请求和返回动作？</summary>

**答**：让机器人随请求上传机型、观测时间和动作接口版本。服务先按模型和输入规格分组，再在动作期限内合批。自回归模型可复用相同前缀的缓存，动作头是否支持合批要单独验证。机器人收到完整动作块后检查时间戳，交给本地控制器执行。监控从采样到首个可执行动作的延迟、超时率和各机型的吞吐量。

**易错**：只有模型和前缀等缓存条件相同的请求才可能复用已有计算。首个词元返回时，动作可能还没生成完整。应单独测量首个可执行动作的延迟。

</details>

<details class="qa" id="q33">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q33</b> · 怎样采集和管理用于 RLHF 的人类偏好数据？</summary>

**答**：把同一输入下的两个回答随机交换左右位置，让标注员选择更好的回答，也允许平局或无法判断。记录输入、两个回答的版本、选项和匿名标注员编号。用重叠样本估计一致性，分歧集中时检查评分规则。按输入划分训练和留出集，比较新旧奖励模型后再上线。采集前清除个人信息，并限制原始记录的访问权限。

**易错**：标注员持续偏向左侧时，一致性指标也可能很好看。应随机交换候选位置，并用独立留出集评估奖励模型。

</details>

<details class="qa" id="q34">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×3</span> <b>Q34</b> · 多种机器人一起采集示教时，怎样设计数据系统？</summary>

**答**：先统一轨迹格式，同时保留机型、原始动作和控制频率。每个动作要注明单位、坐标系和绝对量或增量。相机与本体状态尽量共用采样时钟，保留采样时间、接收时间与标定版本。原始文件按轨迹归档，训练副本按时间对齐、切片，断传后依轨迹编号续传。涉及人员图像时，先按采集约定脱敏。

**易错**：相同的动作步数在不同控制频率下覆盖的时间不同。合并轨迹前，应对齐时间基准，记录各机器人的标定与控制周期。

</details>

<details class="qa" id="q35">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q35</b> · 怎样用大语言模型离线批量标注机器人轨迹？</summary>

**答**：给每段轨迹分配稳定的编号，记录模型、提示词和标注规则版本。按输入长度分批，同一模型和相同前缀可复用缓存。结果按编号逐批写入，重跑时跳过已完成样本。若显存不足，缩小批次后重试。按任务和罕见标签分层抽检，分别统计输入与输出量，再按实际模型的词表和计价方式估算成本。

**易错**：输入缺少公共前缀时，缓存收益有限。长任务应分批保存结果，显存不足时缩小批次，按样本编号恢复进度。

</details>

---

## 机器人系统设计

<details class="qa" id="q36">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×4</span> <b>Q36</b> · 怎样设计机器人的感知、规划和控制系统？</summary>

**答**：先确定机器人要完成的任务、传感器和执行器。感知模块识别障碍和目标，状态估计融合传感器推算位姿。规划器据此生成满足碰撞和运动约束的轨迹，底层控制器跟踪轨迹。各环节按自身时延和带宽运行。执行中监测障碍、状态过期与通信中断，必要时停机或重规划。先用录制数据和仿真回归，再在受控条件下接入真机。

**易错**：观测过期时，规划器可能沿用已经失效的轨迹。应根据传感器和执行器的频率设定时限，并验证超时后的停车或重规划行为。

</details>

<details class="qa" id="q37">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×3</span> <b>Q37</b> · 怎样融合相机、激光雷达和 IMU 的观测？</summary>

**答**：先统一时钟，保留传感器采样时间。硬件触发用于对齐曝光或采样时刻。标定相机内参、三种传感器间的外参，以及剩余时间偏差。用 IMU 做高频状态预测，再用视觉和点云约束修正位姿、速度与偏置。可选滤波或滑窗因子图，按计算预算和实测误差取舍。用残差和数据到达率发现异常，某一路失效时切换到仍可观测的组合。

**易错**：时间戳偏移可能被误认为运动。滤波器可以逐条处理惯性测量；滑窗优化可把两帧间的测量预积分为一个约束。

</details>

<details class="qa" id="q38">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×3</span> <b>Q38</b> · 怎样设计一个能按自然语言指令导航的机器人？</summary>

**答**：例如指令要求先到沙发再进厨房，就按顺序保存两个子目标。利用相机和地图寻找目标，把图像中的候选点借助深度与相机外参转换到导航坐标系。规划器只采用可通行的航点，局部控制器负责避障。每完成一段就检查位置和目标是否相符。目标丢失时重新观察，路径受阻时重规划，连续失败时请求协助。

**易错**：每段执行后要检查机器人是否真的前进了。模型反复调用既可能延误避障，也可能一直围着同一个错误目标行动。

</details>

<details class="qa" id="q39">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×3</span> <b>Q39</b> · 怎样设计 SLAM 状态估计模块？</summary>

**答**：前端在相邻图像中匹配特征，剔除错误对应并估计相对位姿。后端联合优化关键帧位姿和地图点，用滑窗控制计算量。有 IMU 时，可把相邻关键帧间的惯性测量预积分成约束。回到熟悉位置时，先检索历史关键帧，再做几何验证，确认后才加入回环约束。跟踪丢失时报告状态，尝试重定位。

**易错**：回环候选需要几何验证。误把相似走廊当作同一位置，会扭曲整条轨迹。采用惯性因子图时，还要处理偏置和预积分的不确定性。

</details>

<details class="qa" id="q40">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q40</b> · 双臂操作系统怎样拆分 ROS 2 节点？</summary>

**答**：把相机驱动、物体位姿估计、双臂规划、关节与夹爪控制分成节点，由状态机协调抓取和交接。连续状态走话题，短查询用服务，需反馈或取消的轨迹执行用动作接口。根据是否允许丢帧、时延上限和发布端兼容性设置 QoS。启动文件分别管理硬件、感知和任务配置，便于在仿真与真机间切换。

**易错**：可靠传输可能因重传增加延迟。相机流应按丢帧容忍度和时效选择服务质量设置，并检查发布端与订阅端是否兼容。

</details>
