import falcon
from handlers import SignupResource, LoginResource, DepositResource, WithdrawResource, BalanceResource

app = falcon.App()

app.add_route('/signup', SignupResource())
app.add_route('/login', LoginResource())
app.add_route('/deposit', DepositResource())
app.add_route('/withdraw', WithdrawResource())
app.add_route('/balance', BalanceResource())
