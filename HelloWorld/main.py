# region imports
from AlgorithmImports import *
# endregion

class UpgradedRedOrangeAnguilline(QCAlgorithm):

    def initialize(self):
        self.set_start_date(2024, 1, 1)
        self.set_end_date(2025,1,1)
        self.set_cash(100000)

        spy = self.add_equity("SPY", Resolution.DAILY)
        # self.add_forex self.add_future etc

        spy.set_data_normalization_mode(DataNormalizationMode.RAW)

        self.spy = spy.symbol

        ##
        self.set_benchmark("SPY")
        self.set_brokerage_model(BrokerageName.INTERACTIVE_BROKERS_BROKERAGE, AccountType.MARGIN)

        self.entryPrice = 0
        self.period = timedelta(31)
        self.nextEntryTime = self.time


    def on_data(self, data: Slice):
        if not data[self.spy]:
            return
    
        price = data[self.spy].close
        self.debug(f"Current close price for {self.spy}: {price}")
        # or data.bars[self.spy].close or self.secutiries[self.spy].close

        if not self.portfolio.invested:
            if self.nextEntryTime <= self.time:
                self.set_holdings(self.spy, 1)
                #self.market_order(self.spy, int(self.portfolio.cash / price))
                self.log("BUY SPY @" + str(price))
                self.entryPrice = price
        elif self.entryPrice * 1.1 < price or self.entryPrice * 0.9 > price:
            self.liquidate(self.spy)
            #can also use market_order
            self.log("SELL SPY @" + str(price))
            self.nextEntryTime = self.time + self.period




