from rest_framework import serializers
from .models import AccountType, Account, BankAccount, BankTransaction, JournalEntry, JournalEntryLine, FiscalPeriod

class AccountTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = AccountType
        fields = '__all__'
        read_only_fields = ['id']

class AccountSerializer(serializers.ModelSerializer):
    account_type_name = serializers.CharField(source='account_type.name', read_only=True)
    parent_code = serializers.CharField(source='parent_account.account_code', read_only=True)
    class Meta:
        model = Account
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at', 'created_by', 'updated_by']

class JournalEntryLineSerializer(serializers.ModelSerializer):
    account_name = serializers.CharField(source='account.account_name', read_only=True)
    account_code = serializers.CharField(source='account.account_code', read_only=True)
    branch_name = serializers.CharField(source='branch.name', read_only=True)
    class Meta:
        model = JournalEntryLine
        exclude = ['journal_entry']

class JournalEntrySerializer(serializers.ModelSerializer):
    lines = JournalEntryLineSerializer(many=True, read_only=True)
    total_debit = serializers.SerializerMethodField()
    total_credit = serializers.SerializerMethodField()
    is_balanced = serializers.SerializerMethodField()

    def get_total_debit(self, obj):
        return sum(l.debit for l in obj.lines.all())

    def get_total_credit(self, obj):
        return sum(l.credit for l in obj.lines.all())

    def get_is_balanced(self, obj):
        return obj.is_balanced()

    class Meta:
        model = JournalEntry
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at', 'created_by', 'updated_by']

class JournalEntryWriteSerializer(serializers.ModelSerializer):
    lines = JournalEntryLineSerializer(many=True)
    class Meta:
        model = JournalEntry
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at', 'created_by', 'updated_by']

    def validate(self, data):
        lines = data.get('lines', [])
        total_debit = sum(l.get('debit', 0) for l in lines)
        total_credit = sum(l.get('credit', 0) for l in lines)
        if total_debit != total_credit:
            raise serializers.ValidationError('Journal entry must be balanced (Total Debit = Total Credit).')
        return data

    def create(self, validated_data):
        lines_data = validated_data.pop('lines')
        entry = JournalEntry.objects.create(**validated_data)
        for line_data in lines_data:
            JournalEntryLine.objects.create(journal_entry=entry, **line_data)
        return entry

class BankAccountSerializer(serializers.ModelSerializer):
    class Meta:
        model = BankAccount
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at', 'created_by', 'updated_by']

class BankTransactionSerializer(serializers.ModelSerializer):
    bank_name = serializers.CharField(source='bank_account.bank_name', read_only=True)
    class Meta:
        model = BankTransaction
        fields = '__all__'


class FiscalPeriodSerializer(serializers.ModelSerializer):
    closed_by_name = serializers.CharField(source='closed_by.full_name', read_only=True, default='')
    class Meta:
        model = FiscalPeriod
        fields = '__all__'
        read_only_fields = ['closed_at', 'closed_by']
