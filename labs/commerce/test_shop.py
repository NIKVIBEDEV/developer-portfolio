import unittest
from concurrent.futures import ThreadPoolExecutor
from shop import Shop, CheckoutError

class ShopTests(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
    def test_total_and_stock(self):
        receipt = self.shop.checkout({"desk":2},"order-001")
        self.assertEqual(receipt["total"],259800)
        self.assertEqual(next(x for x in self.shop.catalog() if x["id"]=="desk")["stock"],6)
    def test_retry_same_receipt(self):
        first = self.shop.checkout({"desk":1},"order-002")
        self.assertEqual(first,self.shop.checkout({"desk":1},"order-002"))
        with self.assertRaises(CheckoutError):
            self.shop.checkout({"case":1},"order-002")
    def test_atomic_failure(self):
        with self.assertRaises(CheckoutError):
            self.shop.checkout({"case":1,"desk":99},"order-003")
        self.assertEqual(next(x for x in self.shop.catalog() if x["id"]=="case")["stock"],12)
    def test_invalid_quantity(self):
        for bad in (0,-1,True,1.5,"2"):
            with self.assertRaises(CheckoutError):
                self.shop.checkout({"desk":bad},"order-004")
    def test_concurrent_stock(self):
        def buy(i):
            try:
                self.shop.checkout({"stand":1},f"parallel-{i}")
                return True
            except CheckoutError:
                return False
        with ThreadPoolExecutor(max_workers=8) as pool:
            self.assertEqual(sum(pool.map(buy,range(12))),6)
    def test_unknown_product(self):
        with self.assertRaises(CheckoutError):
            self.shop.checkout({"unknown":1},"order-005")

if __name__ == "__main__":
    unittest.main()
