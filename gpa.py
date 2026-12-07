from decimal import Decimal, InvalidOperation

GRADES = {k: Decimal(v) for k,v in {'A':'4','A-':'3.7','B+':'3.3','B':'3','B-':'2.7','C+':'2.3','C':'2','C-':'1.7','D+':'1.3','D':'1','D-':'0.7','F':'0'}.items()}

def cutoff_date(start, years):
    try: return start.replace(year=start.year-years)
    except ValueError: return start.replace(year=start.year-years, day=28)

def evaluate(rows, start, years=10):
    cutoff = cutoff_date(start, years) if start else None
    results=[]
    for row in rows:
        r=dict(row)
        grade=r.get('grade'); completed=r.get('completed')
        try: credits=Decimal(str(r.get('credits','')))
        except (InvalidOperation, ValueError): credits=Decimal(0)
        valid=grade in GRADES and credits.is_finite() and credits>0
        r.update(valid=valid, hours=credits if valid else Decimal(0), points=credits*GRADES[grade] if valid else Decimal(0), included=False)
        if not valid: status='Enter grade and positive credits'
        elif not start: status='Program start date needed — not counted'
        elif completed is None: status='Completion date needed — not counted'
        elif completed>start: status='After program start — not counted'
        elif completed<cutoff: status='Expired — does not count'
        else:
            r['included']=True
            status='Below C — counted in GPA; review eligibility' if GRADES[grade]<2 else 'Current — included in GPA'
        r['status']=status
        results.append(r)
    return results

def totals(rows):
    hours=sum((r['hours'] for r in rows), Decimal(0))
    points=sum((r['points'] for r in rows), Decimal(0))
    return hours, points, points/hours if hours else None
