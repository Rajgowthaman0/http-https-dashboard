import sys
try:
    from scapy.all import get_if_list
    print("get_if_list():", get_if_list())
except Exception as e:
    print(e)
