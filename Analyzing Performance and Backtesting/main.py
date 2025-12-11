# region imports
from AlgorithmImports import *
# endregion

class SmoothYellowFly(QCAlgorithm):

    def initialize(self):
        self.set_start_date(2018, 1, 1)
        self.set_end_date(2021, 1, 1)
        self.set_cash(100000)
        self.spy = self.add_equity("SPY", Resolution.DAILY).Symbol
        self.bnd = self.add_equity("BND", Resolution.DAILY).Symbol

        length = self.get_parameter("sma_length")
        length = 30 if length is None else int(length)

        self.avg = self.sma(self.spy, int(length), Resolution.DAILY)
        self.rebalance_time = datetime.min
        self.uptrend = True

        

        

    def on_data(self, data: Slice):
        if not self.avg.is_ready or self.spy not in data or self.bnd not in data:
            return
        if data[self.spy].price >= self.avg.current.value:
            if self.time >= self.rebalance_time or not self.uptrend:
                self.set_holdings(self.spy, 0.8)
                self.set_holdings(self.bnd, 0.2)
                self.uptrend = True
                self.rebalance_time = self.time + timedelta(30)
        elif self.time >= self.rebalance_time or self.uptrend:
            self.set_holdings(self.bnd, 0.8)
            self.set_holdings(self.spy, 0.2)
            self.uptrend = False
            self.rebalance_time = self.time + timedelta(30)

        self.plot("Benchmark", "SMA", self.avg.current.value)
