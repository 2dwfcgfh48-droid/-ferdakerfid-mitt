"""Run against a synthetic origin, with every request intercepted."""
from pathlib import Path
import re
import sys
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[2]
source = (root / 'index.html').read_text()
source = re.sub(r"^import .*?;\n", "", source, flags=re.M)
source = re.sub(r'^const SUPABASE_.*?;\n', '', source, flags=re.M)
source = source.replace('const supabase=createClient(SUPABASE_URL,SUPABASE_KEY);',
                        'const supabase={from:t=>window.fixtureDb?window.fixtureDb(t):window.mockQuery};')
source = source.replace('\ninit();', '''
Object.assign(window,{state,tripCostMetrics,renderCostSummary,openCostModal,bindUI,
saveExpenseForItem,restoreLodgingCostForm,budgetExpenses,expensePaidIsk,fxCache,quickCostMeal,paymentDateFx,openEditItem,openQuickCost,openNewItem,populateCategories,populateCurrencies});
''')
def route(req):
    url = req.request.url.split('?')[0]
    if url == 'http://fixture.test/':
        req.fulfill(content_type='text/html', body=source)
    elif url.startswith('http://fixture.test/') and re.fullmatch(r'[\w.-]+\.js', url.split('/')[-1]):
        req.fulfill(content_type='application/javascript',body=(root / url.split('/')[-1]).read_bytes())
    elif url.startswith('https://api.frankfurter.dev/v2/rate/') and 'date=2025-06-08' in req.request.url:
        req.fulfill(status=404,body='')
    elif url.startswith('https://api.frankfurter.dev/v2/rates') and 'to=2025-06-08' in req.request.url:
        req.fulfill(content_type='application/json',body='[{"date":"2025-06-05","rate":125},{"date":"2025-06-06","rate":130}]')
    elif url.startswith('https://api.frankfurter.dev/v2/rate/') and 'date=2025-06-06' in req.request.url:
        req.fulfill(content_type='application/json',body='{"date":"2025-06-06","rate":130}')
    elif url.startswith('https://api.frankfurter.dev/v2/rate/') and 'date=2025-06-09' in req.request.url:
        req.fulfill(content_type='application/json',body='{"date":"2025-06-09","rate":140}')
    else:
        req.abort()
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':393,'height':852},service_workers='block')
    page.on('pageerror',lambda e: print(str(e),file=sys.stderr))
    page.route('**/*',route)
    page.goto('http://fixture.test/')
    page.wait_for_function('window.tripCostMetrics')
    page.evaluate("""() => {
      state.trip={id:'fixture-trip'};state.user={id:'fixture-user'};state.items=[];state.stops=[];
      fxCache.set('EUR_ISK',{rate:140,date:'2025-06-10',checked:Date.now()});
      state.expenses=['booked','estimated'].map((s,i)=>({id:'fixture-'+i,booking_status:s,
        currency_original:'EUR',amount_original:i?20:100,due_date:'2025-01-01'}));
    }""")
    before=page.evaluate('JSON.stringify(state.expenses)')
    m=page.evaluate('tripCostMetrics()')
    assert (m['remainingBooked'],m['estimated'],m['paid'])==(14000,2800,0)
    assert page.evaluate("""CostSharing.project({amount_original:100,currency_original:'EUR',
      notes:'travel-cost-v1:'+JSON.stringify({lodging_split:{v:1,mode:'undecided',currency:'EUR'}})}).share_incomplete""")
    assert page.evaluate('JSON.stringify(state.expenses)')==before
    print('Baseline: booked unpaid 14000, unbooked 2800, paid 0; undecided incomplete.')
    page.evaluate('bindUI(); renderCostSummary(); document.getElementById("tripCostSummary").click()')
    assert page.locator('#costModal').evaluate("e=>e.classList.contains('show')")
    def bars():
        return page.locator('#tripCostProgress,.cost-progress').all_inner_texts()
    assert len(set(bars()))==1 and '16800' in re.sub(r'[^0-9]', '', bars()[0])
    page.evaluate("""() => {
      Object.assign(state.expenses[0],{booking_fx_to_isk:140,booking_fx_date:'2025-05-05',
        occurred_on:'2025-04-01',notes:'original note',amount_eur_at_booking:100});
      const mock={update(row){this.row=row;return this},eq(){return this},select(){return this},
        single(){return Promise.resolve({data:{...state.expenses[0],...this.row}})}};
      window.mockQuery=mock;
      window.form={existingExpenseId:'fixture-0',notes:'original note',date:'2025-04-01',
        itemCurrency:'EUR',itemExpenseStatus:'booked',itemAmount:'100',itemDueDate:'2025-01-01',
        itemPaymentChoice:'partial',itemPaidAmount:'40',itemPaymentDate:'2025-06-08'};
    }""")
    other=page.evaluate('JSON.stringify(state.expenses[1])')
    assert page.evaluate("""async()=>!(await saveExpenseForItem(null,'Synthetic',form)).error""")
    assert page.evaluate('expensePaidIsk(state.expenses[0])')==5200
    page.evaluate("renderCostSummary();openCostModal()")
    assert 'greiðslugengi' in page.locator('#costBreakdown').inner_text()
    assert page.evaluate("JSON.parse(state.expenses[0].notes.slice(15)).last_payment.rate_date")=='2025-06-06'
    assert page.evaluate("JSON.parse(state.expenses[0].notes.slice(15)).note")=='original note'
    page.evaluate("""fxCache.set('EUR_ISK',{rate:150,date:'2025-06-11',checked:Date.now()});
      renderCostSummary();openCostModal()""")
    m=page.evaluate('tripCostMetrics()')
    assert (m['paid'],m['remainingBooked'],m['estimated'],m['total'])==(5200,9000,3000,17200)
    assert len(set(bars()))==1 and '12000' in re.sub(r'[^0-9]', '', bars()[0])
    snapshot=page.evaluate('JSON.stringify(state.expenses)')
    assert page.evaluate("""async()=>!(await saveExpenseForItem(null,'Synthetic',
      {...form,notes:state.expenses[0].notes})).error""")
    assert page.evaluate('JSON.stringify(state.expenses)')==snapshot
    assert page.evaluate("""async()=>!(await saveExpenseForItem(null,'Synthetic',
      {...form,notes:state.expenses[0].notes,itemActualPaidIsk:'5100'})).error""")
    assert page.evaluate('expensePaidIsk(state.expenses[0])')==5100
    assert page.evaluate('JSON.stringify(state.expenses[1])')==other
    page.evaluate("""state.items=[{id:'hotel',category:'lodging',metadata:{}}];
      state.expenses=[{id:'stay',item_id:'hotel',amount_original:100,currency_original:'ISK',
        notes:'travel-cost-v1:'+JSON.stringify({lodging_split:{v:1,mode:'undecided',currency:'ISK',payer:'ours',people:2,ours:2,groups:2}})}];
      renderCostSummary();openCostModal()""")
    assert page.evaluate('tripCostMetrics().missingSplit')==1
    assert page.locator('.cost-track').count()==0
    page.evaluate("""let e=state.expenses[0],meta=JSON.parse(e.notes.slice(15));
      meta.lodging_split.payer='all';e.notes='travel-cost-v1:'+JSON.stringify(meta)""")
    assert page.evaluate('tripCostMetrics().missingSplit')==1
    page.evaluate("""let e=state.expenses[0],meta=JSON.parse(e.notes.slice(15));meta.lodging_split.mode='all';e.notes='travel-cost-v1:'+JSON.stringify(meta);
      e.amount_paid_original=100;renderCostSummary();openCostModal()""")
    assert page.evaluate('tripCostMetrics().paid')==100
    assert page.locator('.cost-track>span').first.evaluate("e=>e.style.width")=='100%'
    page.evaluate("""state.expenses=[{id:'unknown',amount_original:40,currency_original:'XYZ'}];
      state.items=[];renderCostSummary();openCostModal()""")
    assert page.evaluate('tripCostMetrics().missingIsk')==1
    assert page.locator('.cost-track').count()==0
    print('Browser summary, breakdown, stored values, FX, partial/card payments, split and unknown cases passed.')

    assert page.evaluate("async()=> (await paymentDateFx('EUR','2025-06-06')).rate")==130
    page.evaluate('restoreLodgingCostForm()')
    assert page.locator('#lodgingSplitMode').input_value()=='all'
    calculator=page.evaluate('''() => {
      for(const [id,v] of Object.entries({quickCostAmount:'100',quickCostTipMode:'10',
        quickCostSplit:'equal',quickCostPeople:'4',quickCostOurPeople:'2'}))
        document.getElementById(id).value=v;
      return quickCostMeal();
    }''')
    assert (calculator['tip_cents'],calculator['our_cents'])==(1000,5500)
    page.evaluate('''state.items=[{id:'primary',category:'lodging',metadata:{}},
      {id:'backup',category:'lodging',metadata:{lodging_plan:{group_id:'primary'}}},
      {id:'cancel',category:'lodging',metadata:{lodging_plan:{role:'cancelled',
        cancellation_fee:30,refund_received:70}}}];
      state.expenses=state.items.map(i=>({id:i.id+'-cost',item_id:i.id,currency_original:'ISK',
        amount_original:100,amount_paid_original:i.id==='cancel'?100:0}));''')
    snapshot=page.evaluate('JSON.stringify([state.items,state.expenses])')
    m=page.evaluate('tripCostMetrics()')
    assert (m['total'],m['paid'])==(130,30)
    assert page.evaluate('JSON.stringify([state.items,state.expenses])')==snapshot
    print('Historical same-day and prior publication, default, alternative lodging, refund and tip calculator passed.')
    # A failed lookup cannot replace the recorded payment or any other row.
    page.evaluate("""state.expenses=[{id:'fixture-0',item_id:null,amount_original:100,
      currency_original:'EUR',booking_status:'booked',amount_paid_original:30,paid_isk_reference:3799,
      amount_paid_isk:4100,amount_isk_at_booking:13567,booking_fx_to_isk:130,
      booking_fx_date:'2025-04-02',occurred_on:'2025-04-01',due_date:'2025-01-01',
      notes:'legacy'}];state.items=[]""")
    snapshot=page.evaluate('JSON.stringify(state.expenses)')
    assert page.evaluate("""async()=>!!(await saveExpenseForItem(null,'Synthetic',
      {...form,notes:'legacy',itemPaymentDate:'2025-03-03'})).error""")
    assert page.evaluate('JSON.stringify(state.expenses)')==snapshot
    assert page.evaluate("""async()=>!(await saveExpenseForItem(null,'Renamed',
      {...form,notes:'legacy',itemPaidAmount:'30',itemActualPaidIsk:'4100'})).error""")
    after=page.evaluate('state.expenses[0]')
    import json
    for key,value in json.loads(snapshot)[0].items():
        assert after[key]==value,(key,after[key],value)
    print('Missing payment FX refused before expense write; legacy baselines, dates, card and notes preserved on edit.')
    # Earlier lodging form data may encode an intentional or default undecided selection.
    page.evaluate("""() => {
      const stay={id:'fixture-form-stay',category:'lodging',title:'Synthetic room',metadata:{}};
      const config={v:1,mode:'undecided',currency:'EUR',payer:'ours',people:2,ours:2,groups:2,
        manual:null,repaid_cents:0,payment_mode:'unpaid'};
      state.items=[stay];state.editingItemId=stay.id;
      state.expenses=[{id:'fixture-form-cost',item_id:stay.id,booking_status:'booked',status:'booked',
        amount_original:73,amount_paid_original:0,currency_original:'EUR',due_date:'2025-03-12',
        notes:'travel-cost-v1:'+JSON.stringify({lodging_split:config})}];
      window.fixtureBefore=JSON.stringify([state.items,state.expenses]);
      for(const [id,v] of Object.entries({itemCategory:'lodging',itemAmount:'73',itemCurrency:'EUR',
        itemExpenseStatus:'booked',itemPaymentChoice:'unpaid',itemDueDate:'2025-03-12'})){
        const el=document.getElementById(id);
        if(el.tagName==='SELECT'&&![...el.options].some(x=>x.value===v))el.add(new Option(v,v));
        el.value=v;
      }
      restoreLodgingCostForm(stay);
    }""")
    assert page.locator('#lodgingSplitMode').input_value()=='undecided'
    assert not page.locator('#lodgingSplitAll').is_checked()
    assert page.locator('#itemAmount').input_value()=='73'
    assert page.locator('#itemDueDate').input_value()=='2025-03-12'
    assert page.locator('#lodgingSplitSummary').text_content().count('Óákveðið')>=2
    assert page.evaluate('JSON.stringify([state.items,state.expenses])===fixtureBefore')
    print('Synthetic booked, unpaid EUR stay with due date and unchecked group payer preserved in lodging form.')
    # Submit through both registered Save buttons with the form's original card value.
    page.on('dialog',lambda d:d.accept())
    for quick in (False,True):
        page.goto('http://fixture.test/')
        page.wait_for_function('window.tripCostMetrics')
        page.evaluate("""quick=>{
          populateCategories();populateCurrencies();bindUI();
          state.trip={id:'test-trip',name:'Test',country_code:'IS',status:'planned'};
          state.trips=[state.trip];state.user={id:'fixture-user'};state.stops=[];
          const meta=quick?{quick_cost:true}:{lodging_cost_split:{v:1,mode:'all',currency:'EUR',
            payer:'ours',payment_mode:'partial',people:2,ours:2,groups:2,manual:null,repaid_cents:0}};
          state.items=[{id:'test-item',trip_id:state.trip.id,category:quick?'food':'lodging',
            title:'Synthetic',status:'booked',local_date:'2027-02-01',end_local_date:'2027-02-02',metadata:meta}];
          const notes=quick?{kind:'primary',category:'food'}:{kind:'primary',category:'lodging',lodging_split:meta.lodging_cost_split};
          state.expenses=[{id:'test-expense',item_id:'test-item',trip_id:state.trip.id,title:'Synthetic',
            currency_original:'EUR',booking_status:'booked',status:'booked',amount_original:100,
            amount_paid_original:30,amount_paid_isk:4100,paid_isk_reference:3799,
            occurred_on:'2027-02-01',booking_fx_to_isk:140,notes:'travel-cost-v1:'+JSON.stringify(notes)}];
          window.writes=[];window.fixtureDb=table=>({
            update(payload){this.payload=payload;writes.push(table);return this},
            insert(payload){this.newId=table+'-new';this.payload=payload;writes.push(table);return this},
            eq(){return this},is(){return this},select(){return this},
            single(){return Promise.resolve({data:{...(this.newId?{id:this.newId}:table==='expenses'?state.expenses[0]:state.items[0]),...this.payload}})}
          });
        }""",quick)
        def open_form():
            page.evaluate("openQuickCost('test-item','test-expense')" if quick else "openEditItem('test-item')")
        def submit():
            button='saveQuickCostBtn' if quick else 'saveItemBtn'
            page.evaluate("id=>document.getElementById(id).click()",button)
            page.wait_for_function("!state.savingItem && !state.quickCost?.saving")
        open_form()
        paid_id='quickCostPaid' if quick else 'itemPaidAmount'
        card_id='quickCostActualIsk' if quick else 'itemActualPaidIsk'
        date_id='quickCostPaymentDate' if quick else 'itemPaymentDate'
        def field(id,value,notify=False):
            page.evaluate("""([id,v,notify])=>{const e=document.getElementById(id);e.value=v;
                if(notify)e.dispatchEvent(new Event('input',{bubbles:true}));}""",[id,value,notify])
        assert page.locator('#'+card_id).input_value()=='4100'
        field('quickCostName' if quick else 'itemTitle','Synthetic edit')
        submit()
        assert page.evaluate('writes')==['trip_items','expenses'],page.locator('#toast').text_content()
        assert page.evaluate('[state.expenses[0].amount_paid_isk,state.expenses[0].paid_isk_reference]')==[4100,3799]
        open_form()
        field(paid_id,'50')
        assert page.locator('#'+card_id).input_value()=='4100'
        page.evaluate('writes.length=0')
        snapshot=page.evaluate('JSON.stringify([state.items,state.expenses])')
        for date in ('2099-01-01','2025-04-04'):
            field(date_id,date)
            submit()
            assert page.evaluate('writes')==[]
            assert page.evaluate('JSON.stringify([state.items,state.expenses])')==snapshot
        field(date_id,'2025-06-09')
        submit()
        assert page.evaluate('writes')==['trip_items','expenses'],page.locator('#toast').text_content()
        assert page.evaluate('expensePaidIsk(state.expenses[0])')==6900
        assert page.evaluate('state.expenses[0].amount_paid_isk') is None
        assert page.evaluate('JSON.parse(state.expenses[0].notes.slice(15)).last_payment.previous_card_isk')==4100
        open_form()
        field(paid_id,'60')
        field(card_id,'8200',True)
        field(date_id,'2025-06-09')
        submit()
        assert page.evaluate('expensePaidIsk(state.expenses[0])')==8200
        open_form()
        field(paid_id,'65')
        field(card_id,'8200',True)
        field(date_id,'2025-06-09')
        submit()
        assert page.evaluate('state.expenses[0].amount_paid_isk')==8200
        assert page.evaluate('JSON.parse(state.expenses[0].notes.slice(15)).last_payment.card_total_isk')==8200
        print(('Quick cost' if quick else 'Lodging')+': unchanged edit, two rejected saves with zero writes, composite 6900 and confirmed total 8200 passed.')

    page.evaluate("openNewItem('lodging')")
    for key,v in {'itemTitle':'New synthetic stay','itemStatus':'booked','itemCurrency':'EUR',
                  'itemAmount':'100','itemExpenseStatus':'booked','itemPaymentChoice':'partial',
                  'itemPaidAmount':'20','itemDate':'2027-04-02','itemLodgingEnd':'2027-04-04'}.items():
        field(key,v)
    page.evaluate('writes.length=0')
    before=page.evaluate('JSON.stringify([state.items,state.expenses])')
    quick=False
    for day in ('2099-01-01','2025-04-04'):
        field('itemPaymentDate',day)
        submit()
        assert page.evaluate('writes')==[]
        assert page.evaluate('JSON.stringify([state.items,state.expenses])')==before
    field('itemPaymentDate','2025-06-09')
    submit()
    assert page.evaluate('writes')==['trip_items','expenses'],page.locator('#toast').text_content()
    assert page.evaluate("state.expenses.at(-1).item_id")=='trip_items-new'
    assert page.evaluate("expensePaidIsk(state.expenses.at(-1))")==2800
    print('New lodging: two rejected saves with zero inserts, valid save linked new item and expense.')

    # Cancel and clear the price in the same submit. Observe even attempted deletes.
    page.evaluate("""() => {
      state.items=[state.items.at(-1)];state.expenses=[state.expenses.at(-1)];
      Object.assign(state.expenses[0],{amount_paid_original:40,amount_paid_isk:5500});
      const db=window.fixtureDb;
      window.fixtureDb=table=>Object.assign(db(table),{
        delete(){writes.push('delete '+table);return this}
      });
      openEditItem(state.items[0].id);
    }""")
    before=page.evaluate('JSON.stringify([state.items,state.expenses])')
    field('lodgingRole','cancelled')
    page.locator('#lodgingCancelledConfirmed').evaluate('e=>e.checked=true')
    field('itemAmount','',True)
    page.locator('#itemPaymentChoice').select_option('unpaid',force=True)
    page.evaluate('writes.length=0')
    submit()
    assert page.evaluate('writes')==[],page.evaluate('writes')
    assert 'Varðveittu skráð verð' in page.locator('#toast').text_content(),page.locator('#toast').text_content()
    assert page.evaluate('JSON.stringify([state.items,state.expenses])')==before
    page.evaluate('openEditItem(state.items[0].id)')
    field('lodgingRole','cancelled')
    page.locator('#lodgingCancelledConfirmed').evaluate('e=>e.checked=true')
    submit()
    assert page.evaluate('writes')==['trip_items','expenses'],page.locator('#toast').text_content()
    assert page.evaluate('state.items[0].metadata.lodging_plan.role')=='cancelled'
    previous=json.loads(before)[1][0]
    saved=page.evaluate('state.expenses[0]')
    for key in ('id','item_id','amount_original','currency_original','amount_paid_original',
                'amount_paid_isk','paid_isk_reference','booking_fx_date','occurred_on','notes'):
        assert previous[key]==saved[key],key
    print('Cancellation: clearing a partially paid price rejected before writes or deletes; valid cancellation retained invoice and payment.')
