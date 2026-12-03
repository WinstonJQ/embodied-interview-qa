from pathlib import Path
import re,copy,collections

P=Path(__file__).resolve().parents[1] / 'docs/interviews/08_coding_systemdesign.md'
class ListNode:
    def __init__(self,val=0,next=None):self.val,self.next=val,next
class TreeNode:
    def __init__(self,val=0,left=None,right=None):self.val,self.left,self.right=val,left,right
def linked(xs):
    head=None
    for x in reversed(xs):head=ListNode(x,head)
    return head
def vals(n):
    out=[]
    while n:out.append(n.val);n=n.next
    return out
blocks={re.search(r'<b>(Q\d+)</b>',b)[1]:re.search(r'```python\n([\s\S]*?)\n```',b)[1] for b in re.findall(r'<details\b[\s\S]*?</details>',P.read_text()) if 'qa-handcoding' in b}
results=[]
for q,c in blocks.items():
    ns={'ListNode':ListNode,'TreeNode':TreeNode}
    exec(compile(c,q,'exec'),ns)
    if q=='Q01':assert ns['length_of_longest_substring']('abcabcbb')==3 and ns['length_of_longest_substring']('')==0
    elif q=='Q02':
        for f in ['reverse_list','reverse_recursive']:assert vals(ns[f](linked([1,2,3])))==[3,2,1]
    elif q=='Q03':assert sorted(ns['three_sum']([-1,0,1,2,-1,-4]))==[[-1,-1,2],[-1,0,1]]
    elif q=='Q04':
        x=ns['LRUCache'](2);x.put(1,1);x.put(2,2);assert x.get(1)==1;x.put(3,3);assert x.get(2)==-1
    elif q=='Q05':
        for f in ['kth_largest_heap','kth_largest_quickselect']:assert ns[f]([3,2,1,5,6,4],2)==5
    elif q=='Q06':assert ns['max_subarray']([-2,1,-3,4,-1,2,1,-5,4])==6 and ns['max_subarray']([-3,-1,-2])==-1
    elif q=='Q07':assert vals(ns['reverse_k_group'](linked([1,2,3,4,5]),2))==[2,1,4,3,5]
    elif q=='Q08':assert ns['max_profit']([7,1,5,3,6,4])==5 and ns['max_profit']([3,2,1])==0
    elif q=='Q09':assert ns['trap']([0,1,0,2,1,0,1,3,2,1,2,1])==6
    elif q=='Q10':assert ns['level_order'](TreeNode(1,TreeNode(2),TreeNode(3)))==[[1],[2,3]]
    elif q=='Q11':assert sorted(ns['two_sum']([2,7,11,15],9))==[0,1]
    elif q=='Q12':assert ns['num_islands']([list('110'),list('010'),list('001')])==2
    elif q=='Q13':
        x=linked([1,2,3]);x.next.next.next=x.next;assert ns['has_cycle'](x) and ns['find_cycle_entry'](x) is x.next
    elif q=='Q14':assert ns['subarray_sum']([1,1,1],2)==2 and ns['subarray_sum']([0,0],0)==3
    elif q=='Q15':
        a,b=TreeNode(2),TreeNode(3);r=TreeNode(1,a,b);assert ns['lowest_common_ancestor'](r,a,b) is r
    elif q=='Q16':assert ns['is_valid']('([])') and not ns['is_valid']('([)]')
    elif q=='Q17':assert ns['max_sliding_window']([1,3,-1,-3,5,3,6,7],3)==[3,3,5,5,6,7]
    elif q=='Q18':
        x=ns['MinStack']();x.push(2);x.push(1);x.push(1);x.pop();assert x.getMin()==1;x.pop();assert x.getMin()==2
    elif q=='Q19':assert ns['merge']([[1,3],[2,6],[8,10]])==[[1,6],[8,10]]
    elif q=='Q20':assert vals(ns['merge_k_lists']([None,linked([1,4]),linked([1,3,5])]))==[1,1,3,4,5]
    elif q=='Q21':
        for f in ['length_of_lis','length_of_lis_dp']:assert ns[f]([10,9,2,5,3,7,101,18])==4
    elif q=='Q22':assert ns['oranges_rotting']([[2,1,1],[1,1,0],[0,1,1]])==4
    elif q=='Q23':assert ns['longest_valid_parentheses'](')()())')==4
    elif q=='Q24':assert ns['min_distance']('horse','ros')==3 and ns['min_distance']('','a')==1
    elif q=='Q25':assert ns['longest_palindrome']('babad') in ['bab','aba']
    elif q=='Q26':assert len(ns['permute']([1,2,3]))==6
    elif q=='Q27':assert vals(ns['remove_nth_from_end'](linked([1,2,3]),3))==[2,3]
    elif q=='Q28':assert len(ns['generate_parenthesis'](3))==5
    elif q=='Q29':assert ns['longest_common_subsequence']('abcde','ace')==3
    elif q=='Q30':assert ns['majority_element']([2,2,1,1,1,2,2])==2
    results.append(q)
print('PASS:',len(results),'道算法代码题的代表用例与边界用例')
