from django.db import models


class Province(models.Model):
    name = models.CharField("نام استان", max_length=100, unique=True)

    is_active = models.BooleanField("فعال", default=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ["name"]
        verbose_name = "استان"
        verbose_name_plural = "استان‌ها"


class City(models.Model):
    province = models.ForeignKey(Province, on_delete=models.PROTECT, verbose_name="استان")
    name = models.CharField("نام شهر", max_length=100)

    is_active = models.BooleanField("فعال", default=True)

    def __str__(self):
        return f"{self.province}، {self.name}"

    class Meta:
        ordering = ["province__name", "name"]
        constraints = [
            models.UniqueConstraint(fields=["province", "name"], name="shipping_unique_city")
        ]
        verbose_name = "شهر"
        verbose_name_plural = "شهرها"


class ProvinceRate(models.Model):
    province = models.OneToOneField(Province, on_delete=models.PROTECT, verbose_name="استان")
    enabled = models.BooleanField("ارسال مجاز", default=True)
    fee = models.PositiveIntegerField("هزینه ارسال (تومان)")
    free_threshold = models.PositiveIntegerField("حد ارسال رایگان", null=True, blank=True)
    estimate = models.CharField("زمان تقریبی ارسال", max_length=150, blank=True)

    def __str__(self):
        return self.province.name

    class Meta:
        verbose_name = "تعرفه استان"
        verbose_name_plural = "تعرفه‌های استان"


class CityRate(models.Model):
    city = models.OneToOneField(City, on_delete=models.PROTECT, verbose_name="شهر")
    enabled = models.BooleanField("ارسال مجاز", default=True)
    fee = models.PositiveIntegerField("هزینه ارسال (تومان)")
    free_threshold = models.PositiveIntegerField("حد ارسال رایگان", null=True, blank=True)
    estimate = models.CharField("زمان تقریبی ارسال", max_length=150, blank=True)

    def __str__(self):
        return f"{self.city.name} — {self.city.province.name}"

    class Meta:
        verbose_name = "تعرفه شهر"
        verbose_name_plural = "تعرفه‌های شهر"
