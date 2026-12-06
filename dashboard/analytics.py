def kpis(data):
    return dict(customers=len(data), churned=int(data.churned.sum()),
                retained=len(data) - int(data.churned.sum()), rate=data.churned.mean(),
                tenure=data.tenure_months.mean(), charges=data.monthly_charges.mean())


def summarize(data, fields):
    result = data.groupby(fields, observed=False).churned.agg(
        customers="size", churned="sum", rate="mean").reset_index()
    return result
