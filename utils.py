def calculate_average(numbers):
    if  numbers is None or len(numbers)==0:
        return 0
    else :
        return sum(numbers)/len(numbers)

def calculate_sum(numbers):
    if numbers is None or len(numbers)==0:
        return 0
    return sum(numbers)

def calculate_variance(numbers):
    if numbers is None or len(numbers)==0:
        return 0
    avg=sum(numbers)/len(numbers)
    total=sum((x - avg) ** 2 for x in numbers)
    return total/len(numbers)
tool_registry={
        "sum":{"func":calculate_sum,"name":"求和"},
        "average":{"func":calculate_average,"name":"求平均值"},
        "variance":{"func":calculate_variance,"name":"求方差"}
    }  