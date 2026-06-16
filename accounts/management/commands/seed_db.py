from datetime import date, timedelta
from decimal import Decimal
from random import randint, choice

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.db import transaction

from credits.models import CreditRequest, RepaymentSchedule
from repayments.models import Payment
from insurance.models import InsuranceProduct, Subscription
from chat.models import Conversation, Message
from notifications.models import Notification

User = get_user_model()


class Command(BaseCommand):
    help = "Remplit la base de données avec des données de démonstration"

    def handle(self, *args, **options):
        with transaction.atomic():
            self._create_users()
            self._create_insurance_products()
            self._create_credit_requests()
            self._create_subscriptions()
            self._create_conversations()
            self._create_notifications()
        self.stdout.write(self.style.SUCCESS("Données de démonstration créées avec succès."))

    def _create_users(self):
        if User.objects.exists():
            self.stdout.write("Des utilisateurs existent déjà, saut de la création.")
            return

        self.admin = User.objects.create_superuser(
            username="admin",
            email="admin@cofinance.ci",
            password="admin123",
            first_name="Koffi",
            last_name="Admin",
            role="ADMIN",
            phone="+2250100000000",
            region="Abidjan",
        )
        self.agent = User.objects.create_user(
            username="agent1",
            email="agent1@cofinance.ci",
            password="agent123",
            first_name="Aminata",
            last_name="Diallo",
            role="AGENT",
            phone="+2250100000001",
            region="Abidjan",
        )
        self.agent2 = User.objects.create_user(
            username="agent2",
            email="agent2@cofinance.ci",
            password="agent123",
            first_name="Moussa",
            last_name="Koné",
            role="AGENT",
            phone="+2250100000002",
            region="Bouaké",
        )
        self.clients = []
        client_data = [
            ("fatou", "Fatou", "Touré", "+2250100000010", "Abidjan", "Commerçante"),
            ("mamadou", "Mamadou", "Sow", "+2250100000011", "Bouaké", "Agriculteur"),
            ("aicha", "Aïcha", "Cissé", "+2250100000012", "Abidjan", "Micro-entrepreneuse"),
            ("kouame", "Kouamé", "N'Guessan", "+2250100000013", "Yamoussoukro", "Agriculteur"),
            ("marie", "Marie", "Kouassi", "+2250100000014", "Abidjan", "Commerçante"),
        ]
        for i, (uname, fn, ln, phone, region, job) in enumerate(client_data):
            c = User.objects.create_user(
                username=uname,
                email=f"{uname}@client.ci",
                password="client123",
                first_name=fn,
                last_name=ln,
                role="CLIENT",
                phone=phone,
                region=region,
            )
            self.clients.append(c)
        self.stdout.write(f"{1 + 2 + len(self.clients)} utilisateurs créés.")

    def _create_insurance_products(self):
        if InsuranceProduct.objects.exists():
            return
        products = [
            ("Assurance Vie Simple", "Couverture vie de base pour micro-entrepreneurs", Decimal("2500"), Decimal("500000"), 12),
            ("Assurance Décès-Invalidité", "Protection décès et invalidité permanente", Decimal("3500"), Decimal("1000000"), 12),
            ("Assurance Multirisque", "Couverture complète vie, décès et accidents", Decimal("5000"), Decimal("2000000"), 12),
            ("Assurance Santé Mobile", "Frais médicaux de base pour toute la famille", Decimal("4500"), Decimal("750000"), 6),
        ]
        for name, desc, premium, coverage, duration in products:
            InsuranceProduct.objects.create(
                name=name, description=desc,
                monthly_premium=premium, coverage_amount=coverage,
                duration_months=duration,
            )
        self.stdout.write(f"{len(products)} produits d'assurance créés.")

    def _create_credit_requests(self):
        if CreditRequest.objects.exists():
            return
        statuses = [CreditRequest.Status.SUBMITTED, CreditRequest.Status.UNDER_REVIEW,
                     CreditRequest.Status.APPROVED, CreditRequest.Status.DISBURSED]
        for client in self.clients:
            for _ in range(randint(1, 3)):
                amount = Decimal(str(randint(5, 50))) * Decimal("10000")
                income = amount * Decimal(str(randint(3, 6)))
                cr = CreditRequest.objects.create(
                    client=client,
                    amount=amount,
                    purpose=choice(["Achat de stock", "Équipement", "Fonds de roulement", "Rénovation"]),
                    duration_months=choice([3, 6, 12]),
                    status=choice(statuses),
                    monthly_income=income,
                )
                if cr.status in (CreditRequest.Status.APPROVED, CreditRequest.Status.DISBURSED):
                    cr.agent = choice([self.agent, self.agent2])
                    cr.save()
                    self._generate_schedule(cr)
                    if cr.status == CreditRequest.Status.DISBURSED:
                        self._create_payments(cr)
        self.stdout.write("Demandes de crédit créées.")

    def _generate_schedule(self, credit):
        annual_rate = Decimal("0.12")
        monthly_rate = annual_rate / Decimal("12")
        total_interest = credit.amount * monthly_rate * credit.duration_months
        total_to_pay = credit.amount + total_interest
        monthly_payment = total_to_pay / credit.duration_months
        schedules = []
        for i in range(credit.duration_months):
            due = date.today() + timedelta(days=30 * (i - 2))
            schedules.append(RepaymentSchedule(
                credit_request=credit,
                installment_number=i + 1,
                due_date=due,
                principal_amount=credit.amount / credit.duration_months,
                interest_amount=monthly_payment - credit.amount / credit.duration_months,
                total_amount=monthly_payment,
                is_paid=i < 2,
            ))
        RepaymentSchedule.objects.bulk_create(schedules)

    def _create_payments(self, credit):
        paid_schedules = credit.schedules.filter(is_paid=True)
        for s in paid_schedules:
            Payment.objects.create(
                credit_request=credit,
                agent=choice([self.agent, self.agent2]),
                amount=s.total_amount,
                payment_date=s.due_date,
                payment_method=choice(["CASH", "OM", "WAVE", "MTN"]),
                reference=f"PAY-{credit.id}-{s.installment_number}",
            )

    def _create_subscriptions(self):
        if Subscription.objects.exists():
            return
        products = list(InsuranceProduct.objects.all())
        for client in self.clients[:3]:
            product = choice(products)
            start = date.today() - timedelta(days=randint(30, 180))
            Subscription.objects.create(
                product=product,
                client=client,
                start_date=start,
                end_date=start + timedelta(days=30 * product.duration_months),
                is_active=True,
            )
        self.stdout.write("Souscriptions d'assurance créées.")

    def _create_conversations(self):
        if Conversation.objects.exists():
            return
        for i, client in enumerate(self.clients[:3]):
            convo = Conversation.objects.create(
                client=client,
                agent=self.agent,
                subject=choice(["Question sur mon crédit", "Problème de remboursement",
                                "Informations assurance", "Aide connexion"]),
                status=choice([Conversation.Status.OPEN, Conversation.Status.IN_PROGRESS, Conversation.Status.CLOSED]),
            )
            Message.objects.create(conversation=convo, sender=client, content=f"Bonjour, j'ai besoin d'aide pour mon dossier.")
            if convo.status != Conversation.Status.OPEN:
                Message.objects.create(conversation=convo, sender=self.agent, content="Bonjour, je prends votre demande en charge. Que puis-je faire pour vous ?")
            if convo.status == Conversation.Status.CLOSED:
                Message.objects.create(conversation=convo, sender=client, content="Merci pour votre aide.")
                Message.objects.create(conversation=convo, sender=self.agent, content="Avec plaisir ! N'hésitez pas à nous recontacter.")
        self.stdout.write("Conversations de démonstration créées.")

    def _create_notifications(self):
        if Notification.objects.exists():
            return
        notifications = []
        clients = User.objects.filter(role="CLIENT")
        for client in clients:
            credits = CreditRequest.objects.filter(client=client)
            for cr in credits:
                if cr.status == CreditRequest.Status.APPROVED:
                    notifications.append(Notification(
                        recipient=client,
                        title="Crédit approuvé",
                        message=f"Votre demande de crédit #{cr.id} de {cr.amount} FCFA a été approuvée.",
                        type="CREDIT_UPDATE",
                    ))
                elif cr.status == CreditRequest.Status.DISBURSED:
                    notifications.append(Notification(
                        recipient=client,
                        title="Crédit décaissé",
                        message=f"Votre crédit #{cr.id} de {cr.amount} FCFA a été décaissé.",
                        type="CREDIT_UPDATE",
                    ))
                elif cr.status == CreditRequest.Status.UNDER_REVIEW:
                    notifications.append(Notification(
                        recipient=client,
                        title="Crédit en analyse",
                        message=f"Votre demande #{cr.id} est en cours d'analyse par un agent.",
                        type="CREDIT_UPDATE",
                    ))
            subs = Subscription.objects.filter(client=client)
            for sub in subs:
                notifications.append(Notification(
                    recipient=client,
                    title="Souscription confirmée",
                    message=f"Votre souscription {sub.product.name} est active jusqu'au {sub.end_date}.",
                    type="SUBSCRIPTION",
                ))
            convos = Conversation.objects.filter(client=client)
            for convo in convos:
                if convo.status != Conversation.Status.CLOSED:
                    notifications.append(Notification(
                        recipient=client,
                        title="Message non lu",
                        message=f"Vous avez des messages dans la conversation \"{convo.subject}\".",
                        type="MESSAGE",
                    ))
        agents = User.objects.filter(role="AGENT")
        for agent in agents:
            unassigned = CreditRequest.objects.filter(agent__isnull=True, status=CreditRequest.Status.SUBMITTED)
            if unassigned.exists():
                notifications.append(Notification(
                    recipient=agent,
                    title="Nouvelles demandes en attente",
                    message=f"{unassigned.count()} demande(s) de crédit en attente d'assignation.",
                    type="SYSTEM",
                ))
        Notification.objects.bulk_create(notifications)
        self.stdout.write(f"{len(notifications)} notifications créées.")
