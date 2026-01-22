class MyList:
    def __init__(self,data):
        self.data = list(data)

    def __len__(self):
        return len(self.data)

    def __getitem__(self, index):
        return self.data[index]

    def __setitem__(self, key, value):
        self.data[key] = value

    def __contains__(self, item):
        return item in self.data

    def __repr__(self):
        return f'{self.data}'



nums = MyList([10, 20, 30, 40, 50])
print(nums[1])        # 20
print(nums[1:])      # [20, 30, 40]
nums[2] = 99
print(99 in nums)           # MyList([10, 20, 99, 40, 50])
print(nums[::-1])     # [50, 40, 99, 20, 10]