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
saveExpenseForItem,restoreLodgingCostForm,budgetExpenses,expensePaidIsk,fxCache,quickCostMeal,paymentDateFx,openEditItem,openQuickCost,openNewItem,openCategory,closeModal,populateCategories,populateCurrencies});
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
        req.fulfill(content_type='application/json',body='[{"base":"EUR","quote":"ISK","date":"2025-06-05","rate":125},{"base":"EUR","quote":"ISK","date":"2025-06-06","rate":130}]')
    elif url.startswith('https://api.frankfurter.dev/v2/rate/') and 'date=2025-06-06' in req.request.url:
        req.fulfill(content_type='application/json',body='{"base":"EUR","quote":"ISK","date":"2025-06-06","rate":130}')
    elif url.startswith('https://api.frankfurter.dev/v2/rate/') and 'date=2025-06-09' in req.request.url:
        req.fulfill(content_type='application/json',body='{"base":"EUR","quote":"ISK","date":"2025-06-09","rate":140}')
    else:
        req.abort()
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':393,'height':852},timezone_id='Asia/Tokyo',service_workers='block')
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
        if not quick:
            page.evaluate("""state.expenses[0].due_date='2027-01-15';
                state.items[0].metadata.cancellation={mode:'deadline',date:'2027-01-20',
                    time:null,timezone:'Atlantic/Reykjavik',lead_days:3}""")
            for width in (393,1024):
                page.set_viewport_size({'width':width,'height':852})
                open_form()
                for kind,label in [('Payment','Greiðsluáminning'),('Cancellation','Afbókunaráminning')]:
                    button=page.locator('#item'+kind+'Calendar')
                    button.evaluate("e=>{for(let p=e.parentElement;p;p=p.parentElement)if(p.tagName==='DETAILS')p.open=true}")
                    hint=button.locator('..').get_by_text('Færsla í dagatal símans. Uppfærist ekki sjálfkrafa.',exact=True)
                    assert button.inner_text()==label+' í dagatal'
                    assert hint.is_visible()
                    b,h=button.bounding_box(),hint.bounding_box()
                    assert h['y']>=b['y']+b['height']-1 and h['x']+h['width']<=width
                    button.click()
                    assert page.locator('#cancellationCalendarModal').is_visible()
                    assert page.locator('#calendarDownload').get_attribute('download').endswith('.ics')
                    page.evaluate("closeModal('cancellationCalendarModal',true)")
                page.locator('#itemTitle').fill('Breytt prófbókun')
                for kind,label in [('Payment','greiðsluáminningu'),('Cancellation','afbókunaráminningu')]:
                    assert page.locator('#item'+kind+'Calendar').inner_text()=='Vista og setja '+label+' í dagatal'
                assert page.evaluate('writes')==[]
            page.set_viewport_size({'width':393,'height':852})
            print('Both calendar actions, save-first labels, stacked hints and ICS previews passed at 393 and 1024 px.')
        open_form()
        paid_id='quickCostPaid' if quick else 'itemPaidAmount'
        card_id='quickCostActualIsk' if quick else 'itemActualPaidIsk'
        date_id='quickCostPaymentDate' if quick else 'itemPaymentDate'
        def field(id,value,notify=False):
            page.evaluate("""([id,v,notify])=>{const e=document.getElementById(id);e.value=v;
                if(notify)e.dispatchEvent(new Event('input',{bubbles:true}));}""",[id,value,notify])
        card=page.locator('#'+card_id)
        card.evaluate("e=>{for(let p=e.parentElement;p;p=p.parentElement)if(p.tagName==='DETAILS')p.open=true}")
        assert card.is_visible()
        assert page.get_by_label('Samtals greitt hingað til í ISK (valfrjálst)',exact=True).filter(visible=True).count()==1
        hint=page.locator('#'+card_id+'Hint')
        assert hint.is_visible() and 'Ekki telja með ógreiddar eftirstöðvar.' in hint.inner_text()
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
        field(date_id,'2025-06-09',True)
        output='#'+('quickCost' if quick else 'item')+'PaymentPreview'
        page.wait_for_function("id=>document.querySelector(id).textContent.includes('gengisdagur')",arg=output)
        assert '6900' in re.sub(r'[^0-9]','',page.locator(output).text_content())
        assert page.evaluate('writes')==[]
        submit()
        assert page.evaluate('writes')==['trip_items','expenses'],page.locator('#toast').text_content()
        assert page.evaluate('expensePaidIsk(state.expenses[0])')==6900
        assert page.evaluate('state.expenses[0].amount_paid_isk') is None
        assert page.evaluate('JSON.parse(state.expenses[0].notes.slice(15)).last_payment.previous_card_isk')==4100
        open_form()
        field(paid_id,'60')
        field(card_id,'8200',True)
        assert 'Staðfest samanlögð kortagreiðsla' in page.locator(output).text_content()
        field(date_id,'2025-06-09')
        submit()
        assert page.evaluate('expensePaidIsk(state.expenses[0])')==8200
        open_form()
        field(paid_id,'65')
        field(card_id,'8200',True)
        assert 'Staðfest samanlögð kortagreiðsla' in page.locator(output).text_content()
        field(date_id,'2025-06-09')
        submit()
        assert page.evaluate('state.expenses[0].amount_paid_isk')==8200
        assert page.evaluate('JSON.parse(state.expenses[0].notes.slice(15)).last_payment.card_total_isk')==8200
        print(('Quick cost' if quick else 'Lodging')+': unchanged edit, two rejected saves with zero writes, composite 6900 and confirmed total 8200 passed.')

        # At this instant the device is already on June 9 while UTC is still June 8.
        page.clock.set_fixed_time('2025-06-08T15:30:00Z')
        page.evaluate("state.expenses[0].due_date='2025-08-12';writes.length=0")
        open_form()
        mode=page.locator('#'+('quickCostPayment' if quick else 'itemPaymentChoice'))
        date_input=page.locator('#'+date_id)
        snap=page.evaluate('JSON.stringify(state.expenses)')
        assert date_input.input_value()==''
        mode.select_option('full',force=True)
        assert date_input.input_value()=='2025-06-09'
        page.wait_for_function("id=>document.querySelector(id).textContent.includes('09-06-2025')",arg=output)
        mode.select_option('partial',force=True)
        assert date_input.input_value()==''
        mode.select_option('unpaid',force=True)
        mode.select_option('full',force=True)
        assert date_input.input_value()=='2025-06-09'
        field(date_id,'',True)
        mode.select_option('partial',force=True)
        mode.select_option('full',force=True)
        assert date_input.input_value()==''
        field(date_id,'2025-06-06',True)
        mode.select_option('partial',force=True)
        mode.select_option('full',force=True)
        assert date_input.input_value()=='2025-06-06'
        page.wait_for_function("id=>document.querySelector(id).textContent.includes('06-06-2025')",arg=output)
        assert page.evaluate('writes')==[] and page.evaluate('JSON.stringify(state.expenses)')==snap
        submit()
        assert page.evaluate('state.expenses[0].amount_paid_original')==100
        assert page.evaluate('JSON.parse(state.expenses[0].notes.slice(15)).last_payment.date')=='2025-06-06'
        assert page.evaluate('state.expenses[0].due_date')=='2025-08-12'
        page.evaluate('writes.length=0')
        snap=page.evaluate('JSON.stringify(state.expenses)')
        open_form()
        assert mode.input_value()=='full' and date_input.input_value()==''
        mode.select_option('partial',force=True)
        mode.select_option('full',force=True)
        assert date_input.input_value()=='' and page.evaluate('writes')==[]
        assert page.evaluate('JSON.stringify(state.expenses)')==snap
        print(('Quick cost' if quick else 'Lodging')+': local-day suggestion, withdrawal, manual clear/date, explicit save and fully paid reopen passed.')
        page.clock.set_fixed_time('2026-12-05T12:00:00Z')

    write_count=page.evaluate('writes.length')
    page.evaluate("openNewItem('lodging')")
    split=page.locator('#lodgingSplitMode')
    assert split.input_value()=='all'
    assert split.locator('option').first.evaluate('o=>o.label')=='Allur kostnaður er okkar'
    assert split.locator('option').last.get_attribute('value')=='undecided'
    assert split.locator('option').last.evaluate('o=>o.label')=='Skipting ekki ákveðin'
    assert page.evaluate('writes.length')==write_count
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

    # Category entry -> booking editor, then the same expense in the budget.
    page.evaluate("closeModal('quickCostModal',true);closeModal('costModal',true)")
    for category in ('flight','train','lodging'):
        page.evaluate('''category=>{
          const e=state.expenses[0],i=state.items[0];i.metadata={};i.category=category;
          Object.assign(e,{notes:null,amount_paid_original:0,amount_paid_isk:null,
            paid_isk_reference:null,booking_fx_to_isk:130,amount_isk_at_booking:13000});
          fxCache.set('EUR_ISK',{rate:140,date:'2025-06-09',checked:Date.now()});
          writes.length=0;openCategory(category);
        }''',category)
        label=page.locator('#categoryItems').inner_text()
        numbers=lambda t:re.sub(r'[^0-9]','',t)
        assert '13000' in numbers(label) and '14000' in numbers(label),label
        page.evaluate('''fxCache.set('EUR_ISK',{rate:150,date:'2025-06-10',checked:Date.now()});
            openCategory(state.items[0].category)''')
        label=page.locator('#categoryItems').inner_text()
        assert '13000' in numbers(label) and '15000' in numbers(label)
        page.locator('#categoryItems [data-edit-item]').first.click()
        assert page.locator('#itemPaymentPreview').text_content()==''
        page.locator('#itemPaymentChoice').select_option('full',force=True)
        field('itemPaymentDate','2025-06-06',True)
        page.wait_for_function("document.getElementById('itemPaymentPreview').textContent.includes('gengisdagur')")
        assert '13000' in numbers(page.locator('#itemPaymentPreview').text_content())
        assert page.evaluate('writes')==[]
        page.evaluate("closeModal('itemModal',true);document.querySelector('#tripCostSummary').click()")
        label=page.locator('#costBreakdown').inner_text()
        assert '13000' in numbers(label) and '15000' in numbers(label)
        page.evaluate("closeModal('costModal',true)")
    print('Flight, train and lodging category and budget: fixed 13000, current 14000 then 15000. Full payment preview 13000 before saving.')
    page.evaluate("""() => {
      openEditItem(state.items[0].id);
      const fetchOriginal=window.fetch;window.historyCalls=0;
      window.fetch=(url,options)=>{
        if(!String(url).includes('date='))return fetchOriginal(url,options);
        historyCalls++;
        if(url.endsWith('2025-06-03'))return new Promise(resolve=>window.finishLate=()=>resolve(
          new Response(JSON.stringify({base:'EUR',quote:'ISK',date:'2025-06-03',rate:90}))));
        if(url.endsWith('2025-06-04'))return Promise.resolve(new Response(JSON.stringify(
          {base:'USD',quote:'ISK',date:'2025-06-04',rate:999})));
        return fetchOriginal(url,options);
      };
    }""")
    field('itemPaymentDate','2025-06-03',True)
    assert page.evaluate('historyCalls')==0
    page.locator('#itemPaymentChoice').select_option('full',force=True)
    page.wait_for_function('typeof window.finishLate==="function"')
    field('itemPaymentDate','2025-06-04',True)
    page.wait_for_function("document.getElementById('itemPaymentPreview').textContent.includes('Greiðslugengi vantar')")
    field('itemPaymentDate','2025-06-06',True)
    page.wait_for_function("document.getElementById('itemPaymentPreview').textContent.includes('gengisdagur')")
    expected=page.locator('#itemPaymentPreview').text_content()
    page.evaluate('async()=>{finishLate();await new Promise(resolve=>setTimeout(resolve,0))}')
    assert page.locator('#itemPaymentPreview').text_content()==expected
    assert page.evaluate('writes')==[]
    print('Unpaid: zero historical calls. Wrong currency refused. Delayed earlier response discarded. Zero writes.')
    # Confirm an ambiguous old split explicitly, then compare a real group advance.
    page.evaluate("""() => {
      closeModal('itemModal',true);
      const e=state.expenses[0],meta={v:1,mode:'undecided',currency:'EUR',payer:'ours',
        payment_mode:'unpaid',people:2,ours:1,groups:2,manual:null,repaid_cents:0};
      e.notes='travel-cost-v1:'+JSON.stringify({kind:'primary',lodging_split:meta});
      state.items[0].metadata={lodging_cost_split:meta};
      openCostModal();
    }""")
    assert 'Óúthlutað' in page.locator('#costBreakdown').inner_text()
    assert page.evaluate('tripCostMetrics().missingSplit')==1
    write_count=page.evaluate('writes.length')
    page.locator('#costBreakdown [data-cost-expense]').first.click()
    assert page.locator('#lodgingSplitMode').input_value()=='undecided'
    assert page.evaluate('writes.length')==write_count
    page.locator('#lodgingSplitMode').select_option('all',force=True)
    submit()
    assert page.evaluate('tripCostMetrics().total')==15000
    assert page.evaluate('tripCostMetrics().paid')==0
    page.evaluate('openEditItem(state.items[0].id)')
    assert page.locator('#lodgingSplitMode').input_value()=='all'
    page.locator('#lodgingSplitMode').select_option('people',force=True)
    field('lodgingSplitPeople','2',True)
    field('lodgingSplitOurs','1',True)
    page.locator('#itemPaymentChoice').select_option('full',force=True)
    page.locator('#lodgingSplitAll').evaluate("e=>{e.checked=true;e.dispatchEvent(new Event('change',{bubbles:true}))}")
    field('itemPaymentDate','2025-06-06',True)
    page.wait_for_function("document.getElementById('itemPaymentPreview').textContent.includes('gengisdagur')")
    assert '13000' in numbers(page.locator('#itemPaymentPreview').text_content())
    submit()
    assert page.evaluate('tripCostMetrics().paid')==6500
    assert page.evaluate("JSON.parse(state.expenses[0].notes.slice(15)).advance.owed_cents")==5000
    print('Unallocated 100 EUR explicitly assigned without payment. Group advance: paid 13000 ISK, own 6500 ISK, due back 50 EUR.')

    # One invoice, observed in the open editor, both totals, and the reopened editor.
    page.evaluate("""() => {
      const e=state.expenses[0],i=state.items[0],meta=JSON.parse(e.notes.slice(15));
      Object.assign(meta.lodging_split,{mode:'all',payment_mode:'unpaid',payer:'ours'});
      meta.advance=null;delete meta.last_payment;delete meta.payment_history;
      i.metadata.lodging_cost_split=meta.lodging_split;
      Object.assign(e,{notes:'travel-cost-v1:'+JSON.stringify(meta),booking_fx_to_isk:140,
        amount_isk_at_booking:14000,amount_paid_original:0,amount_paid_isk:null,paid_isk_reference:null});
      openEditItem(i.id);writes.length=0;
    }""")
    page.locator('#itemPaymentChoice').select_option('partial',force=True)
    field('itemPaidAmount','40',True)
    field('itemPaymentDate','2025-06-06',True)
    def verify_preview(paid):
        if not page.locator('#bookingPaymentDetails').evaluate('e=>e.open'):
            page.locator('#bookingPaymentDetails > summary').click()
        assert page.locator('#itemPaymentPreview').is_visible()
        page.wait_for_function("p=>document.getElementById('itemPaymentPreview').textContent.replace(/[^0-9]/g,'').includes(p)",arg=paid)
        content=numbers(page.locator('#itemPaymentPreview').inner_text())
        assert '8400' in content and '9000' in content,content
    verify_preview('5200')
    assert page.evaluate('writes')==[]
    submit()
    for paid,total in [(5200,14200),(5100,14100)]:
        page.evaluate("renderCostSummary(); document.getElementById('tripCostSummary').click()")
        for selector in ['#tripCostProgress','#costModalTotal .cost-progress']:
            content=numbers(page.locator(selector).inner_text())
            assert str(paid) in content and '9000' in content
        assert str(total) in numbers(page.locator('#tripCostTotal').inner_text())
        detail=numbers(page.locator('#costBreakdown').inner_text())
        assert '8400' in detail and '9000' in detail
        page.locator('#costBreakdown [data-cost-expense]').first.click()
        assert page.locator('#lodgingSplitMode').input_value()=='all'
        verify_preview(str(paid))
        if paid==5200:
            field('itemActualPaidIsk','5100',True)
            verify_preview('5100')
            submit()
    print('Reopened 100 EUR invoice: fixed remaining 8400, current remaining 9000, paid 5200 or actual 5100, totals 14200 or 14100.')

    # Same unpaid 60 EUR, first with only the booking rate and then with neither rate.
    page.evaluate("fxCache.delete('EUR_ISK');localStorage.removeItem('travel-fx-v1:EUR_ISK')")
    for rate in (140,None):
        page.evaluate("r=>state.expenses[0].booking_fx_to_isk=r",rate)
        page.evaluate("closeModal('itemModal',true);openCostModal()")
        breakdown=page.locator('#costBreakdown').inner_text()
        page.locator('#costBreakdown [data-cost-expense]').first.click()
        if not page.locator('#bookingPaymentDetails').evaluate('e=>e.open'):
            page.locator('#bookingPaymentDetails > summary').click()
        for content in (breakdown,page.locator('#itemPaymentPreview').inner_text()):
            assert 'Ógreitt á núgengi' not in content,content
            if rate:
                assert 'Ógreitt á bókunargengi til vara: ' in content
                assert '8400' in numbers(content.split('Ógreitt á bókunargengi til vara: ')[1])
            else:
                assert 'Ógreitt: Gengi vantar' in content,content
    print('Booking-rate fallback labelled in the budget and open editor; both report missing FX when neither rate is available.')

    page.evaluate("""state.trip.status='completed';state.items=[];
      closeModal('itemModal',true);writes.length=0;
      fxCache.set('EUR_ISK',{rate:999,date:'2025-06-10',checked:Date.now()});""")
    for original_paid,card,fixed,stored,paid,unpaid,incomplete in [
        (0,None,None,14000,0,14000,False), (40,5100,None,14000,5100,8400,False),
        (40,None,5200,14000,5200,8400,False), (40,None,None,14000,0,8400,True),
        (0,None,None,None,0,0,True)]:
        page.evaluate("""([p,c,f,b])=>state.expenses=[{id:'legacy',amount_original:100,
          currency_original:'EUR',booking_status:'booked',amount_paid_original:p,
          amount_paid_isk:c,paid_isk_reference:f,booking_fx_to_isk:null,amount_isk_at_booking:b}]""",
          [original_paid,card,fixed,stored])
        snapshot=page.evaluate('JSON.stringify(state.expenses)')
        page.evaluate('renderCostSummary();openCostModal()')
        m=page.evaluate('tripCostMetrics()')
        assert (m['paid'],m['remainingBooked'],m['total'],bool(m['missingIsk']))==(paid,unpaid,paid+unpaid,incomplete)
        detail=page.locator('#costBreakdown').inner_text()
        assert 'Ógreitt á vistuðu viðmiði:' in detail
        if stored:
            assert str(unpaid) in numbers(detail.split('Ógreitt á vistuðu viðmiði:')[1])
        else:
            assert 'Ógreitt á vistuðu viðmiði: Gengi vantar' in detail
        for selector in ('#tripCostProgress','#costModalTotal .cost-progress'):
            bar=page.locator(selector)
            assert bool(bar.locator('.cost-track').count())!=incomplete
            if incomplete:
                assert 'Óreiknað' in bar.inner_text()
            else:
                assert str(paid) in numbers(bar.inner_text()) and str(unpaid) in numbers(bar.inner_text())
        assert page.evaluate('JSON.stringify(state.expenses)')==snapshot
        assert page.evaluate('writes')==[]
    print('Archived legacy invoice: 14000 unpaid, 5100 + 8400 = 13500, fixed and unknown paid portions preserved; no writes.')
