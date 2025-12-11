# region imports
from datetime import datetime, timedelta
from AlgorithmImports import *
# endregion

class AdaptableYellowGreenJackal(QCAlgorithm):

    def initialize(self):
        self.set_start_date(2018, 1, 1)
        self.set_end_date(2025, 1, 1)
        self.set_cash(100000) #real trading use acct balance

        self.qqq = self.add_equity("QQQ", Resolution.HOUR).symbol

        self.entry_ticket = None
        self.stop_market_ticket = None
        self.entry_time = datetime.min
        self.stop_market_order_filltime = datetime.min
        self.highest_price = 0

       

    def on_data(self, data: Slice):

        # wait 30 days after last order
        if (self.time - self.stop_market_order_filltime).days < 30:
            return
        price = self.securities[self.qqq].price

        # send entry limit order
        if not self.portfolio.invested and not self.transactions.get_open_orders(self.qqq):
            #calculate how much qqq we must buy to allocate 90% of portfolio
            quantity = self.calculate_order_quantity(self.qqq, 0.9)
            self.entry_ticket = self.limit_order(self.qqq, quantity, price)
            self.entry_time = self.time

        # move limit price if not filled after one day
        if (self.entry_time - self.time).days > 1 and self.entry_ticket.status != OrderStatus.FILLED:
            self.entry_time = self.time
            update_fields = UpdateOrderFields()
            update_fields.limit_price = price
            self.entry_ticket.update(update_fields)

        # move up trailing stop price
        if self.stop_market_order is not None and self.portfolio.invested:
            if price > self.highest_price:
                self.highest_price = price
                update_fields = UpdateOrderFields()
                update_fields.stop_price = price * 0.95
                self.stop_market_ticket.update(update_fields)

    def on_order_event(self, orderEvent):
        if orderEvent.status != OrderStatus.FILLED:
            return

        # send stop loss order if entry order is filled
        if self.entry_ticket is not None and self.entry_ticket.order_id == orderEvent.order_id:
            self.stop_market_ticket = self.stop_market_order(self.qqq, -self.entry_ticket.quantity, 0.95*self.entry_ticket.average_fill_price)

        # save fill time of stoploss order
        if self.stop_market_ticket is not None and self.stop_market_ticket.order_id == orderEvent.order_id:
            self.stop_market_order_filltime = self.time
            self.highest_price = 0
