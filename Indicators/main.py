# region imports
from AlgorithmImports import *
from collections import deque
# endregion

class CalmFluorescentYellowBaboon(QCAlgorithm):

    def initialize(self):
        self.set_start_date(2024, 1, 1)
        self.set_end_date(2025, 1, 1)
        self.set_cash(100000)
        self.spy = self.add_equity("SPY", Resolution.DAILY).symbol

        #self.avg = self.sma( self.spy, 30, Resolution.DAILY)
       # closing_prices = self.history(self.spy, 30, Resolution.DAILY)['close']
       # for time, price in closing_prices.loc[self.spy]:
       #     self.avg.update(time, price)

        self.avg = CustomSimpleMovingAverage("CustomSMA", 30)
        self.register_indicator(self.spy, self.sma, Resolution.DAILY)
        

    def on_data(self, data: Slice):
        if not self.avg.is_ready:
            return

        ##try to replace this request using min and max indicators
        hist = self.history(self.spy, timedelta(365), Resolution.DAILY)
        low = min(hist["low"])
        high = max(hist["high"])

        price = self.securities[self.spy].price

        if price * 1.05 >= high and self.avg.current.value < price:
            if not self.portfolio[self.spy].is_long:
                self.set_holdings(self.spy, 1)

        elif price * 0.95 <= low and self.avg.current.value > price:
            if not self.portfolio[self.spy].is_short:
                self.set_holdings(self.spy, -1)

        else:
            self.liquidate()
        
        self.plot("Benchmark", "52w-high", high)
        self.plot("Benchmark", "52w-low", low)
        self.plot("Benchmark", "SMA", self.avg.current.value)

        
class CustomSimpleMovingAverage(PythonIndicator):
    def __init__(self, name, period):
        self.name = name
        self.time = datetime.min
        self.value = 0
        self.que = deque(maxlen= period)

    def update(self, input):
        self.que.appendleft(input.close)
        self.time = input.end_time
        count = len(self.que)

        self.value = sum(self.que) / count

        return (count == self.que.maxlen)
