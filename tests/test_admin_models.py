import unittest
from django.test import TestCase
from django.contrib.admin.sites import AdminSite
from django.contrib.auth import get_user_model
from datetime import datetime

from users.models import Profile, Category, Wallet, BalanceChange
from users.admin import WalletAdmin, BalanceChangeAdmin

User = get_user_model()


class DummyRequest:
    """Dummy request object for admin tests"""
    pass


# ------------------------
# MODELS TESTS
# ------------------------
class TestWalletModel(TestCase):

    def setUp(self):
        self.user1 = User.objects.create_user(username="user1", password="pass")
        self.profile = Profile.objects.create(user=self.user1)
        self.wallet = Wallet.objects.create(
            name="Test Wallet",
            balance=1000,
            currency="USD",
            wallet_type="Cash"
        )
        self.wallet.profiles.add(self.profile)

    def test_wallet_creation(self):
        self.assertEqual(self.wallet.name, "Test Wallet")
        self.assertEqual(self.wallet.balance, 1000)
        self.assertEqual(self.wallet.currency, "USD")
        self.assertIn(self.profile, self.wallet.profiles.all())

    def test_wallet_str(self):
        self.assertEqual(str(self.wallet), "Test Wallet")

    def test_wallet_profiles_display_method(self):
        # Sprawdzenie metody get_profiles_display jeśli istnieje
        if hasattr(self.wallet, "get_profiles_display"):
            display = self.wallet.get_profiles_display()
            self.assertIn("user1", display)
            self.assertIsInstance(display, str)


class TestBalanceChangeModel(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username="user2", password="pass")
        self.profile = Profile.objects.create(user=self.user)
        self.wallet = Wallet.objects.create(
            name="Wallet BC",
            balance=500,
            currency="EUR",
            wallet_type="Card"
        )
        self.wallet.profiles.add(self.profile)
        self.category = Category.objects.create(name="Food")
        self.bc = BalanceChange.objects.create(
            wallet=self.wallet,
            amount=50,
            description="Groceries",
            category=self.category
        )

    def test_balance_change_creation(self):
        self.assertEqual(self.bc.amount, 50)
        self.assertEqual(self.bc.description, "Groceries")
        self.assertEqual(self.bc.category, self.category)
        self.assertEqual(self.bc.wallet, self.wallet)

    def test_balance_change_str(self):
        self.assertEqual(str(self.bc), f"{self.bc.wallet} - {self.bc.amount}")


class TestProfileCategoryModel(TestCase):

    def test_profile_and_category_creation(self):
        user = User.objects.create_user(username="testuser")
        profile = Profile.objects.create(user=user)
        category = Category.objects.create(name="Health")
        self.assertIsNotNone(profile.id)
        self.assertIsNotNone(category.id)


# ------------------------
# ADMIN TESTS
# ------------------------
class TestWalletAdmin(TestCase):

    def setUp(self):
        self.site = AdminSite()
        self.admin = WalletAdmin(Wallet, self.site)
        self.user = User.objects.create_user(username="admin", password="pass")
        self.profile = Profile.objects.create(user=self.user)
        self.wallet = Wallet.objects.create(
            name="Admin Wallet",
            balance=100,
            currency="USD",
            wallet_type="Cash"
        )
        self.wallet.profiles.add(self.profile)

    def test_list_display_fields(self):
        fields = self.admin.get_list_display(None)
        expected_fields = ('name', 'get_profiles_display', 'balance', 'currency', 'wallet_type', 'created_at')
        for field in expected_fields:
            self.assertIn(field, fields)

    def test_list_filter_fields(self):
        filters = self.admin.get_list_filter(None)
        expected_filters = ('profiles', 'currency', 'wallet_type', 'created_at')
        for f in expected_filters:
            self.assertIn(f, filters)

    def test_search_fields_defined(self):
        self.assertTrue(hasattr(self.admin, "search_fields"))
        self.assertIn('name', self.admin.search_fields)
        self.assertIn('profiles__user__username', self.admin.search_fields)


class TestBalanceChangeAdmin(TestCase):

    def setUp(self):
        self.site = AdminSite()
        self.admin = BalanceChangeAdmin(BalanceChange, self.site)
        self.user = User.objects.create_user(username="user3", password="pass")
        self.profile = Profile.objects.create(user=self.user)
        self.wallet = Wallet.objects.create(
            name="BC Wallet",
            balance=300,
            currency="USD",
            wallet_type="Cash"
        )
        self.wallet.profiles.add(self.profile)
        self.category = Category.objects.create(name="Transport")
        self.bc = BalanceChange.objects.create(
            wallet=self.wallet,
            amount=30,
            description="Bus ticket",
            category=self.category
        )

    def test_list_display_fields(self):
        fields = self.admin.get_list_display(None)
        expected_fields = ('wallet', 'amount', 'description', 'category_name', 'timestamp')
        for field in expected_fields:
            self.assertIn(field, fields)

    def test_list_filter_fields(self):
        filters = self.admin.get_list_filter(None)
        self.assertTrue(('wallet__name' in filters) or any(isinstance(f, tuple) for f in filters))
        self.assertTrue(('category' in filters) or any(isinstance(f, tuple) for f in filters))

    def test_readonly_fields(self):
        self.assertIn('category_name', getattr(self.admin, 'readonly_fields', []))

    def test_date_hierarchy(self):
        self.assertEqual(getattr(self.admin, 'date_hierarchy', ''), 'timestamp')

    def test_ordering(self):
        self.assertEqual(getattr(self.admin, 'ordering', []), ['-timestamp'])

    def test_search_fields_defined(self):
        self.assertTrue(hasattr(self.admin, "search_fields"))
        self.assertIn('wallet__name', self.admin.search_fields)
        self.assertIn('description', self.admin.search_fields)
        self.assertIn('category__name', self.admin.search_fields)


if __name__ == "__main__":
    unittest.main()