"""State-specific page copy. Each entry is written for that state only:
its deductions, its worked example, its mistakes and its questions.
"""

STATE_CONTENT = {
"pennsylvania": {
 "intro": "Pennsylvania taxes wages at a flat 3.07% from the first dollar. Most municipalities add a local earned income tax, and employees pay a 0.07% unemployment contribution. On $75,000 single, state tax is $2,302.50 plus $52.50, before local tax and FICA.",
 "what": [
  "Pennsylvania gives no standard deduction and no personal exemption. The 3.07% rate hits compensation from dollar one, and filing status does not change it, which is why a married couple and a single filer on the same salary owe the same state tax here. Federal tax and FICA sit on top in the usual way: 6.2% Social Security to the $184,500 wage base and 1.45% Medicare on all wages.",
  "The rule that catches people is retirement saving. Employee 401(k) and 403(b) deferrals stay in Pennsylvania taxable compensation even though they leave federal taxable wages, so raising your deferral does not shrink the state line. Section 125 health premiums do come out of Pennsylvania wages, and HSA contributions follow the federal treatment. Then most workers owe a local earned income tax, withheld at the higher of the resident rate where they live and the non-resident rate where they work, plus a local services tax capped at $52 a year."],
 "example_title": "Worked example: $75,000 in Philadelphia",
 "example_note": "A single filer living and working in Philadelphia pays the state layer plus the city wage tax. The calculator uses the resident wage tax rate of 3.735% that applies from July 1, 2026; the rate was 3.74% for the first half of the year, so a full-year stub total will land a few dollars higher than this estimate. Non-residents who work in the city pay 3.425% on Philadelphia earnings instead, and they do not also pay a separate earned income tax on the same wages.",
 "local_note": "Outside Philadelphia, earned income tax rates are set by municipality and school district, so there is no honest single rate to print. Pick the local option in the calculator and type your combined rate; your pay stub or the DCED address search shows it. Philadelphia residents pay wage tax wherever they work, not only inside city limits, and the city base is gross compensation including 401(k), Section 125, HSA and FSA amounts.",
 "mistakes": [
  "Expecting a 401(k) to cut Pennsylvania tax. It cuts federal tax only. A $4,500 deferral on $75,000 saves federal tax at your marginal rate and saves exactly $0 of Pennsylvania tax, because the deferral is still taxable compensation here.",
  "Forgetting the local layer. Two workers on identical salaries, one in a 1% earned income tax township and one in Philadelphia at 3.735%, differ by about $2,051 a year. The state rate is the smaller part of the local story.",
  "Assuming married filing jointly halves something. Pennsylvania has no joint brackets, no joint standard deduction and no spouse exemption, so the state line does not move when filing status changes. Federal tax does; the Commonwealth line does not."],
 "faqs": [
  ("Does Pennsylvania tax 401(k) contributions?",
   "Yes. Employee contributions to a 401(k) or 403(b) are taxable Pennsylvania compensation, even though they are excluded from federal taxable wages. The trade comes later: eligible retirement distributions are generally exempt from Pennsylvania tax, so the Commonwealth taxes the money going in rather than coming out."),
  ("What is the PA paycheck calculator local tax rate?",
   "There is no single rate. Outside Philadelphia, employers withhold the higher of your total resident earned income tax rate and the non-resident rate where you work. Rates vary by municipality and school district, so enter your combined rate in the calculator or check your stub for the exact figure."),
  ("How much is Philadelphia wage tax in 2026?",
   "Residents pay 3.74% until June 30, 2026 and 3.735% from July 1, 2026. Non-residents working in Philadelphia pay 3.43%, then 3.425%. This calculator uses the July 2026 rates, so treat the city line as a close estimate rather than a stub-perfect figure."),
  ("What is the 0.07% deduction on a Pennsylvania stub?",
   "That is the employee unemployment compensation contribution. Pennsylvania withholds 0.07% of total gross wages with no wage cap, unlike the employer tax. On $75,000 it comes to $52.50 a year, small enough to miss and steady enough to appear on every single paycheck."),
  ("Does Pennsylvania have a standard deduction?",
   "No. Pennsylvania allows no standard deduction, no personal exemption and no itemized deductions against compensation. The flat 3.07% applies from the first dollar, which is why lower earners feel the state tax more here than in states that exempt the first slice of income.")],
},
"michigan": {
 "intro": "Michigan taxes wages at a flat 4.25% after a $5,900 exemption per person, and 24 cities add their own income tax. On $75,000 single outside those cities, state tax is $2,936.75; a Detroit resident pays $1,785.60 more in city tax, plus FICA.",
 "what": [
  "The exemption does the work a standard deduction does elsewhere. Single and head of household filers subtract $5,900, a joint return subtracts $11,800, and each dependent adds another $5,900 before the 4.25% rate applies. Michigan tax starts from federal adjusted gross income, so 401(k) deferrals, Section 125 health premiums and payroll HSA contributions all reduce Michigan wages the same way they reduce federal wages.",
  "There is no employee unemployment contribution and no state paid-leave premium in Michigan; unemployment insurance is financed by employer taxes. The extra layer is city tax. Detroit charges 2.4% to residents and 1.2% to non-residents who work in the city, Grand Rapids charges 1.5% and 0.75%, and most other taxing cities charge 1% and 0.5%, each with a per-person exemption such as Detroit's $600."],
 "example_title": "Worked example: $75,000 living and working in Detroit",
 "example_note": "Detroit is the expensive end of Michigan payroll. A resident pays 2.4% on income after a $600 exemption, which on $75,000 is $1,785.60, more than half the state tax itself. A commuter who lives outside the city but works in Detroit pays the 1.2% non-resident rate on Detroit earnings only, so remote days worked from home are not Detroit income. Select your city in the calculator to see the combined line.",
 "local_note": "City tax follows both where you live and where you work. Residents generally pay their home city on all income; non-residents pay the work city only on earnings there. If your city is not listed, choose the custom option and enter its resident or non-resident rate from your stub.",
 "mistakes": [
  "Counting one exemption on a joint return. A couple subtracts $11,800, not $5,900, and each dependent adds $5,900 more. Using one exemption overstates Michigan tax by $250.75 for every person you forgot.",
  "Ignoring Detroit because the state rate looks low. At 2.4%, Detroit resident tax on $75,000 is $1,785.60, which wipes out Michigan's advantage over several higher-rate states. Address, not salary, decides this line.",
  "Assuming a move across a city line changes nothing. Leaving Detroit for a suburb without a city tax, while keeping the same job, drops you to the 1.2% non-resident rate on workdays in the city and can save roughly $893 a year at this salary."],
 "faqs": [
  ("Do I pay Detroit city tax if I work there but live elsewhere?",
   "Yes, at the non-resident rate of 1.2% on income earned in Detroit, after the $600 exemption. Days worked from home outside the city are not Detroit earnings. Detroit residents pay 2.4% on all income wherever it is earned, which is why the same job nets differently by address."),
  ("What is Michigan's personal exemption for 2026?",
   "It is $5,900 per exemption: one for you, one for a spouse on a joint return, and one for each dependent. There is no separate standard deduction and no larger head of household amount, so filing status changes Michigan tax only by changing how many exemptions you claim."),
  ("Does a 401(k) reduce Michigan tax?",
   "Yes. Michigan taxable income starts from federal adjusted gross income, and pre-tax 401(k) deferrals are excluded from federal wages, so they are excluded from Michigan wages too. Section 125 health premiums and payroll HSA contributions get the same treatment, unlike Pennsylvania where deferrals stay taxable."),
  ("Which Michigan cities have an income tax?",
   "Twenty-four cities levy one, including Detroit, Grand Rapids, Lansing, Flint, Jackson, Battle Creek and East Lansing. Detroit has the highest resident rate at 2.4%; most others charge residents 1%. If your city is not in the calculator list, enter its rate with the custom option."),
  ("Is there an employee unemployment deduction in Michigan?",
   "No. Michigan unemployment benefits are paid for by taxes on employers, so nothing for unemployment insurance comes out of your paycheck. There is also no state paid-leave premium for employees in 2026. Your stub deductions are federal tax, FICA, state tax and any city tax.")],
},
"minnesota": {
 "intro": "Minnesota taxes wages in four brackets, 5.35% to 9.85%, after a $15,300 single standard deduction. The Paid Leave premium started January 1, 2026. On $75,000 single, state tax is $3,576.61 and the employee premium adds up to $330, plus FICA.",
 "what": [
  "Minnesota is a graduated state with real filing-status differences. The standard deduction is $15,300 single, $30,600 joint and $23,000 head of household, each dependent adds a $5,300 exemption, and the bracket thresholds widen for joint and head of household filers. At high incomes the standard deduction is reduced under Minn. Stat. 290.0123, by up to 80%, and the dependent exemption phases out under section 290.0121. This calculator applies both reductions rather than using the headline amounts at every income.",
  "The new line on the stub is Paid Leave. The total premium is 0.88% of wages for large employers, and your employer may deduct up to 0.44% of wages from your pay, on wages up to $185,000. Some employers cover more than half, so 0.44% is a ceiling, not a promise; the toggle in the calculator lets you switch it off if your employer pays the whole premium. Minnesota has no local income tax, so there is no city layer to add."],
 "example_title": "Worked example: $75,000 with the Paid Leave premium",
 "example_note": "This example assumes your employer deducts the full employee share of 0.44%. That is $330 a year on $75,000, about $12.69 from each biweekly check. If your employer covers part of the employee share, your premium line will be smaller and take-home pay higher by the same amount. Small employers pay a lower total rate of 0.66%, but the employee ceiling stays 0.44%.",
 "local_note": "Minnesota law bars counties, cities and towns from imposing a new tax on income, so no local income tax belongs in this estimate. If a stub shows a local line, it is likely a benefit, union due or garnishment rather than a city tax.",
 "mistakes": [
  "Using last year's stub as this year's guide. Paid Leave began in 2026, so a 2025 paycheck on the same salary nets more. Comparing offers across the year boundary without the premium overstates 2026 take-home pay by up to $330 at $75,000.",
  "Treating 0.44% as fixed. It is the most an employer may deduct, not the amount every employer deducts. Check your first 2026 stub; if the premium line is lower, switch the toggle off here and the estimate will match your employer.",
  "Forgetting the dependent exemption. Each dependent removes $5,300 from Minnesota taxable income, worth about $360 a year at the 6.80% bracket, on top of the federal child credit. Leaving dependents at zero overstates state tax on every check."],
 "faqs": [
  ("How much is the Minnesota Paid Leave premium from my paycheck?",
   "Your employer may deduct up to 0.44% of your wages, on wages up to $185,000, so the most you can pay in 2026 is $814 a year. The total premium is 0.88% for large employers. If your employer covers more than half, your deduction is smaller than the ceiling."),
  ("What are Minnesota's 2026 tax brackets?",
   "Rates are 5.35%, 6.80%, 7.85% and 9.85%. For single filers the thresholds are $33,310, $109,430 and $203,150 of taxable income; joint and head of household thresholds are wider. The standard deduction comes off first, so brackets apply to taxable income, not gross pay."),
  ("Does Minnesota tax 401(k) contributions?",
   "No. Minnesota tax starts from federal adjusted gross income, so pre-tax 401(k) deferrals, Section 125 health premiums and payroll HSA contributions reduce Minnesota wages just as they reduce federal wages. The Paid Leave premium, however, is figured on wages before those choices help you."),
  ("Is there a Minneapolis or St. Paul city income tax?",
   "No. Minnesota statutes prohibit cities, counties and towns from imposing a new tax on income, so neither Minneapolis nor St. Paul adds a payroll income tax. Your Minnesota deductions are federal tax, FICA, state tax and the Paid Leave premium where your employer deducts it."),
  ("How much is the Minnesota standard deduction for 2026?",
   "It is $15,300 for single filers, $30,600 for married filing jointly and $23,000 for head of household, plus a $5,300 exemption for each dependent. At incomes above $244,400 the deduction phases down by up to 80%, which this calculator applies automatically.")],
},
"wisconsin": {
 "intro": "Wisconsin taxes wages in four brackets, 3.50% to 7.65%, and its standard deduction shrinks as income rises. On $75,000 single the deduction is $7,374.40, not the $13,960 maximum, so state tax is $2,943.52, plus federal tax and FICA.",
 "what": [
  "Wisconsin does not print one standard deduction number because there isn't one. A single filer keeps the full $13,960 only up to $20,119 of income; above that the deduction falls by 12 cents per extra dollar and reaches zero at $136,453. Joint filers start at $25,840 and lose 19.778% of income over $29,040, while head of household starts at $18,030 with a steeper first slope. On top sits a flat $700 exemption for you, a spouse on a joint return and each dependent.",
  "Brackets differ by filing status too: single and head of household share thresholds of $15,110, $51,950 and $332,720, while joint thresholds are $20,150, $69,260 and $443,630. Wisconsin starts from federal adjusted gross income, so 401(k) deferrals, Section 125 premiums and HSA contributions reduce state wages. There is no local income tax and no employee unemployment or paid-leave premium; unemployment insurance is financed solely by employer contributions."],
 "example_title": "Worked example: $75,000 single, deduction worked out",
 "example_note": "The sliding deduction is the whole story at this salary. Income of $75,000 is $54,880 over the $20,120 point where the slide begins, so the deduction is $13,960 less 12% of $54,880, which is $7,374.40. Add the $700 personal exemption and taxable income is $66,925.60. A calculator that subtracts the full $13,960 understates Wisconsin tax by about $349 a year here.",
 "local_note": "Wisconsin law voids any local tax on income, so Milwaukee, Madison and every other Wisconsin city add nothing to payroll. If you live in Wisconsin and work in Illinois, the two states have a reciprocity agreement: with the right certificate you are withheld for Wisconsin instead of Illinois.",
 "mistakes": [
  "Subtracting the maximum standard deduction at any salary. The $13,960 single figure only survives to $20,119 of income. At $75,000 the real deduction is $7,374.40, and using the maximum understates your tax by roughly $13.42 per biweekly check.",
  "Missing that head of household uses single brackets. The head of household advantage in Wisconsin is the larger starting deduction, $18,030 against $13,960, not wider brackets. Above $58,827 of income its deduction follows the single formula anyway.",
  "Expecting a city tax line. Wisconsin prohibits local income taxes outright, so there is no Milwaukee or Madison payroll tax to budget for. Sales and property taxes are where Wisconsin localities raise money, not your paycheck."],
 "faqs": [
  ("How does the Wisconsin sliding standard deduction work?",
   "It shrinks as income rises. Single filers get $13,960 up to $20,119 of income, then lose 12% of income over $20,120 until the deduction reaches zero at $136,453. Joint filers start at $25,840. This calculator works the formula out for your exact income."),
  ("What are Wisconsin's 2026 income tax brackets?",
   "Rates are 3.50%, 4.40%, 5.30% and 7.65%. Single and head of household thresholds are $15,110, $51,950 and $332,720 of taxable income; joint thresholds are $20,150, $69,260 and $443,630. The sliding deduction and $700 exemptions come off before the brackets apply to your income."),
  ("Does Wisconsin have a city income tax?",
   "No. Wisconsin statute provides that no county, city, village or town may levy a tax on income, and any such tax is void. Your paycheck deductions are federal tax, FICA and Wisconsin state tax, with no municipal layer and no employee unemployment contribution."),
  ("How much is the Wisconsin personal exemption?",
   "It is $700 for yourself, $700 for a spouse on a joint return and $700 for each dependent, with $250 more for each spouse aged 65 or older. The exemption is separate from the sliding standard deduction and does not shrink as income rises."),
  ("Does a 401(k) reduce Wisconsin tax?",
   "Yes. Wisconsin taxable income starts from federal adjusted gross income with state modifications, so pre-tax 401(k) deferrals, Section 125 health premiums and payroll HSA contributions all reduce Wisconsin wages. A larger deferral can also preserve more of the sliding standard deduction.")],
},
}

STATE_CONTENT.update({
"ohio": {
 "intro": "Ohio charges no state tax on the first $26,050 of Ohio taxable income, then $332 plus 2.75% on the rest. On $75,000 single, state tax is $1,619. A Columbus worker adds 2.5% city tax, more than the state line, plus FICA.",
 "what": [
  "There is no Ohio standard deduction. Relief comes from a per-person exemption that steps down with income: $2,400 at $40,000 or less, $2,150 to $80,000, $1,900 above that, and nothing once modified adjusted gross income reaches $500,000. A joint return claims the exemption twice and each dependent adds one more, but the $26,050 threshold and the $332 base charge are the same for every filing status.",
  "The cliff at the threshold is real. Taxable income of $26,050 owes nothing; one dollar more owes $332.03, because the $332 covers the first slice once you cross the line. Ohio tax starts from federal adjusted gross income, so 401(k) deferrals reduce state tax. City tax is different: Ohio municipal qualifying wages add 401(k) deferrals back, while Section 125 premiums still come out. Some school districts also levy an income tax on residents, which this calculator does not add."],
 "example_title": "Worked example: $75,000 working in Columbus",
 "example_note": "Columbus withholds 2.5% of qualifying wages earned in the city. Residents owe 2.5% on all income wherever earned, with credit for tax paid to another city up to 2.5%, so a Columbus resident working in a 2% suburb still pays Columbus the remaining 0.5%. On $75,000 the city line is $1,875, beating the $1,619 state line. Pick Columbus in the calculator to see both layers together.",
 "local_note": "Most Ohio cities with an income tax charge between 1% and 3%, and the rate follows where you work, where you live, or both with a credit. Enter your city's rate with the custom option if it is not Columbus. School district income tax, where it exists, is a separate resident-only line on top.",
 "mistakes": [
  "Reading 2.75% as the whole tax. The schedule is $332 plus 2.75% of taxable income over $26,050, after exemptions. Multiplying your full salary by 2.75% overstates Ohio tax at $75,000 by about $443 a year.",
  "Assuming a 401(k) cuts Columbus tax. It cuts federal and Ohio state tax, but municipal qualifying wages add deferrals back, so the city line does not move when you raise your contribution. Section 125 health premiums do reduce city wages.",
  "Budgeting only for the state. In Columbus the city takes $1,875 on $75,000 against $1,619 for the state, and a school district tax can add a third layer. The state rate is the smallest of the three decisions your address makes."],
 "faqs": [
  ("How does Ohio's 2026 flat tax work?",
   "Taxable income up to $26,050 is taxed at 0%. Above that, tax is $332 plus 2.75% of the excess, for every filing status. Exemptions come off first: $2,400, $2,150 or $1,900 per person depending on income, and none at $500,000 or more."),
  ("How much is Columbus city income tax?",
   "Columbus charges 2.5%. Employers withhold 2.5% of qualifying wages earned in Columbus, and residents owe 2.5% on all income wherever earned, with a credit for tax paid to another city up to 2.5%. On $75,000 of Columbus wages the city tax is $1,875 a year."),
  ("Does a 401(k) reduce Ohio city tax?",
   "No. Ohio municipal qualifying wages are Social Security wages with employee 401(k) and 457 deferrals added back, so deferrals do not shrink city tax. They do reduce federal and Ohio state tax. Section 125 health premiums reduce all three, which makes premium elections unusually valuable in Ohio cities."),
  ("What is Ohio's personal exemption for 2026?",
   "It depends on income: $2,400 per person at $40,000 or less, $2,150 from $40,001 to $80,000, $1,900 above $80,000, and zero once modified adjusted gross income reaches $500,000. A joint return claims it for both spouses, and each dependent adds one more exemption."),
  ("Do Ohio school districts tax paychecks?",
   "Some do. Residents of a taxing school district pay a separate school district income tax, withheld by employers, with rates set by each district. This calculator covers state and city tax; check your stub or district for a school district line before treating the estimate as complete.")],
},
"illinois": {
 "intro": "Illinois taxes wages at a flat 4.95% after a $2,925 exemption for each person on the return, with no brackets. On $75,000 single, Illinois tax is $3,567.71, the highest flat-tax state line here, plus federal tax and FICA.",
 "what": [
  "The exemption is the only relief. Single and head of household filers subtract $2,925, a joint return subtracts $5,850, and each dependent adds $2,925 more, with an extra $1,000 for a taxpayer or spouse who is 65 or older or legally blind. The exemption disappears entirely when federal adjusted gross income passes $250,000, or $500,000 on a joint return, a cliff this calculator applies.",
  "Illinois base income starts from federal adjusted gross income, so pre-tax 401(k) deferrals, Section 125 health premiums and payroll HSA contributions all reduce Illinois wages. There is no standard deduction and no itemized deduction to claim instead. Reciprocity matters at the borders: residents of Iowa, Kentucky, Michigan and Wisconsin who work in Illinois can claim exemption from Illinois withholding with Form IL-W-5-NR and be taxed by their home state instead."],
 "example_title": "Worked example: $75,000 single in Chicago",
 "example_note": "Chicago adds no city income tax to this paycheck, so the Illinois line is the whole state story: $75,000 less one $2,925 exemption, times 4.95%, is $3,567.71. Compare a joint return on the same salary: two exemptions cut the tax to $3,422.93, a saving of only $144.78, because the rate never changes. In Illinois, dependents and pre-tax deferrals move the state line more than filing status does.",
 "local_note": "This calculator adds no Illinois city or county wage tax. If you live in one of the reciprocity states and work in Illinois, file Form IL-W-5-NR with your employer so withholding goes to your home state; without the certificate, Illinois withholding continues and you sort it out on the returns.",
 "mistakes": [
  "Claiming one exemption for a family. A joint return with two dependents subtracts four exemptions, $11,700, not $2,925. Forgetting three exemptions overstates Illinois tax by $434.36 a year at the 4.95% rate.",
  "Expecting brackets to help at lower pay. Illinois taxes the first dollar over your exemption at the same 4.95% as the last. A $30,000 single filer still pays about $1,340 of state tax, where Ohio would charge nothing at that level.",
  "Missing the exemption cliff at high income. Once federal adjusted gross income passes $250,000 single or $500,000 joint, the exemption allowance is gone completely, not phased out. A bonus that crosses the line can raise Illinois tax by more than the bonus rate suggests."],
 "faqs": [
  ("What is Illinois' income tax rate for 2026?",
   "It is a flat 4.95% for every filing status, applied after the exemption allowance. There are no brackets, no standard deduction and no itemized deductions. On $75,000 single, the tax is $3,567.71 after one $2,925 exemption, about $137.22 from each biweekly paycheck."),
  ("How much is the Illinois exemption for 2026?",
   "The exemption allowance is $2,925 for each person: you, a spouse on a joint return, and each dependent. An extra $1,000 applies for a taxpayer or spouse aged 65 or older or legally blind. The allowance is lost entirely above $250,000 of federal adjusted gross income, or $500,000 joint."),
  ("Does a 401(k) reduce Illinois tax?",
   "Yes. Illinois base income starts from federal adjusted gross income, and pre-tax 401(k) deferrals are excluded from federal wages, so they reduce Illinois wages too. Section 125 health premiums and payroll HSA contributions work the same way, saving 4.95 cents of state tax per dollar deferred."),
  ("I live in Wisconsin and work in Illinois. Which state withholds?",
   "Illinois has reciprocal withholding agreements with Wisconsin, Iowa, Kentucky and Michigan. File Form IL-W-5-NR with your employer and Illinois withholding stops; your home state taxes the wages instead. Without the certificate, Illinois keeps withholding and you claim the credit or refund when you file."),
  ("Does Chicago have a city income tax?",
   "No city wage tax is added in this calculator for Chicago or other Illinois cities. Your deductions are federal tax, FICA and the flat 4.95% Illinois tax after exemptions. Chicago's higher sales and property taxes affect your budget, but they do not come out of the paycheck.")],
},
"utah": {
 "intro": "Utah taxes wages at a flat 4.45%, then gives a taxpayer credit worth 6% of the federal standard deduction, phased out as income rises. On $75,000 single the credit left is $234.05, so state tax is $3,103.45, plus FICA.",
 "what": [
  "The credit starts at $966 for a single filer, 6% of the $16,100 federal standard deduction, and $1,932 on a joint return, with about $130 more for each dependent. It then shrinks by 1.3 cents for every dollar of Utah income over $18,696 single, $28,045 head of household or $37,392 joint. A single filer runs out of credit near $93,000 of income; a joint return keeps some credit to roughly $186,000.",
  "Because the credit phases out, Utah's effective rate climbs with income even though the statutory rate is flat: about 2.8% at $40,000 single and the full 4.45% once the credit is gone. Utah taxable income starts from federal adjusted gross income, so 401(k) deferrals, Section 125 premiums and HSA contributions reduce it, and a bigger deferral also slows the credit clawback. If adjusted gross income is below the federal standard deduction, Utah tax is zero."],
 "example_title": "Worked example: $75,000 single, credit mostly gone",
 "example_note": "At $75,000 the maths runs: 4.45% of $75,000 is $3,337.50. The credit starts at $966 and loses 1.3% of the $56,304 earned over the $18,696 base, a reduction of $731.95, leaving $234.05. State tax is therefore $3,103.45. A calculator that applies 4.45% with no credit overstates Utah tax here, and one that applies the full credit understates it by far more.",
 "local_note": "This calculator adds no Utah city or county wage tax, and no employee paid-leave or disability premium. Withholding schedules changed during 2026 when the rate cut took effect, so early-2026 stubs may show the old 4.5% pace even though the annual liability uses 4.45%.",
 "mistakes": [
  "Applying 4.45% to the whole salary and stopping. That ignores the taxpayer credit and overstates tax by $234.05 at $75,000 single, and by much more at lower incomes where most of the credit survives.",
  "Assuming the credit is a deduction. It comes off the tax, not off income, and it shrinks 1.3 cents per dollar over the base amount. During the phaseout your real marginal Utah rate is 5.75%, the 4.45% rate plus the 1.3% clawback.",
  "Forgetting dependents in the credit. Each dependent adds 6% of $2,167, about $130 of credit, and pushes the point where the credit disappears roughly $10,000 higher. Large families keep meaningful Utah relief at incomes where a single filer has none."],
 "faqs": [
  ("What is Utah's income tax rate for 2026?",
   "The rate is a flat 4.45% for taxable years beginning on or after January 1, 2026, cut from 4.5% by Senate Bill 60. The same rate applies to every filing status. What changes with status is the taxpayer credit that offsets the tax before you pay it."),
  ("How does the Utah taxpayer credit work?",
   "It equals 6% of your federal standard deduction, plus 6% of $2,167 for each dependent, reduced by 1.3% of Utah income over $18,696 single, $28,045 head of household or $37,392 joint. It cannot go below zero and it is not refundable."),
  ("Does Utah have a standard deduction?",
   "No. Utah subtracts no standard deduction before applying the 4.45% rate. The taxpayer credit does that work instead, which is why two Utah filers on the same salary can owe different tax depending on filing status and dependents, even with one flat rate."),
  ("Does a 401(k) reduce Utah tax?",
   "Yes. Utah taxable income starts from federal adjusted gross income, so pre-tax 401(k) deferrals, Section 125 health premiums and payroll HSA contributions reduce it. During the credit phaseout a deferral saves 5.75% at the margin, because it also preserves credit that would otherwise be clawed back."),
  ("Why did my Utah withholding change during 2026?",
   "The rate cut to 4.45% was enacted during the 2026 session and applied back to January 1, 2026. Paychecks early in the year may have been withheld at the old 4.5% pace. The annual liability uses 4.45%, so any early over-withholding settles when you file.")],
},
"new-mexico": {
 "intro": "New Mexico taxes wages in six brackets, 1.50% to 5.90%, after the federal standard deduction. On $75,000 single, taxable income is $58,900 and state tax is $2,359.30, plus federal tax and FICA. No city wage tax is added.",
 "what": [
  "New Mexico borrows the federal standard deduction: $16,100 single, $32,200 joint and $24,150 head of household for 2026. Brackets then run 1.50%, 3.20%, 4.30%, 4.70%, 4.90% and 5.90%, with joint and head of household thresholds roughly half again as wide as single thresholds. The top 5.90% rate only begins above $210,000 of taxable income single, or $315,000 joint, so most wage earners never reach it.",
  "Because the deduction is federal, filing status moves New Mexico tax twice: once through the deduction and once through the bracket widths. A joint return on $75,000 pays noticeably less state tax than a single filer on the same salary. Taxable income starts from federal adjusted gross income, so 401(k) deferrals, Section 125 premiums and payroll HSA contributions reduce New Mexico wages. New Mexico also allows a $4,000 dependent deduction for joint and head of household filers after the first dependent, and a low- and middle-income exemption of up to $2,500 per person that phases down with income. Both are included in this calculator."],
 "example_title": "Worked example: $75,000 single in Albuquerque",
 "example_note": "Start with $75,000, subtract the $16,100 federal standard deduction, and $58,900 is taxed through the brackets: $82.50 at 1.50%, $352 at 3.20%, $731 at 4.30% and the remaining $25,400 at 4.70%, which is $1,193.80. The total is $2,359.30. No Albuquerque city income tax is added, so the state line is the full local story in this estimate.",
 "local_note": "This calculator adds no New Mexico city or county wage tax and no employee premium. The dependent deduction and low- and middle-income exemption are included; other credits that depend on household details are not, so qualifying families may still owe less.",
 "mistakes": [
  "Applying brackets to gross pay. The federal standard deduction comes off first, so a single filer on $75,000 is taxed on $58,900, not $75,000. Skipping the deduction overstates New Mexico tax by roughly $757 a year at this salary.",
  "Fearing the 5.90% top rate. It starts above $210,000 of taxable income for single filers. At $75,000 your top bracket is 4.70% and your effective state rate is about 3.1% of gross pay, well below the headline rate.",
  "Using single brackets for a joint return. Joint thresholds are wider and the deduction doubles, so a couple on one $75,000 salary pays materially less than a single filer. Leaving filing status on single overstates the state line on every check."],
 "faqs": [
  ("What are New Mexico's income tax brackets for 2026?",
   "Six rates apply: 1.50%, 3.20%, 4.30%, 4.70%, 4.90% and 5.90%. Single thresholds are $5,500, $16,500, $33,500, $66,500 and $210,000 of taxable income; joint and head of household thresholds are $8,000, $25,000, $50,000, $100,000 and $315,000 of taxable income after the federal standard deduction is subtracted from your pay."),
  ("Does New Mexico have a standard deduction?",
   "New Mexico subtracts the federal standard deduction or itemized deductions from income before applying its brackets. For 2026 that is $16,100 single, $32,200 married filing jointly and $24,150 head of household, so federal deduction changes flow straight into your New Mexico tax."),
  ("Does a 401(k) reduce New Mexico tax?",
   "Yes. New Mexico income starts from federal adjusted gross income, and pre-tax 401(k) deferrals are excluded from federal wages, so they reduce New Mexico taxable income too. Section 125 health premiums and payroll HSA contributions get the same treatment at your marginal bracket rate."),
  ("Why is my effective New Mexico rate below 5.90%?",
   "The 5.90% rate applies only to taxable income above $210,000 single or $315,000 joint. Lower slices are taxed at 1.50% to 4.90%, and the federal standard deduction removes the first slice entirely. On $75,000 single, state tax of $2,359.30 is about 3.1% of gross pay."),
  ("Are New Mexico dependent amounts included here?",
   "Yes. Joint and head of household filers get a $4,000 deduction for each dependent after the first, and the low- and middle-income exemption of up to $2,500 per person is applied and phased down with income. Other household credits are not included, so some families may owe less.")],
},
"texas": {
 "intro": "Texas has no state income tax: its constitution bars a tax on individuals' net incomes, and there is no city wage tax. On $75,000 single, federal tax is $7,670 and FICA is $5,737.50, leaving $61,592.50 a year before benefits.",
 "what": [
  "What still comes out is federal. Income tax follows the 2026 brackets after the standard deduction for your filing status, Social Security takes 6.2% of wages to the $184,500 wage base, and Medicare takes 1.45% of all wages plus 0.9% above the additional Medicare threshold. Pre-tax choices still matter: a 401(k) deferral cuts federal tax but not FICA, while Section 125 health premiums and payroll HSA contributions cut both.",
  "The trade for no income tax sits outside the paycheck. Texas funds itself heavily through property tax and sales tax, so the comparison that matters is total cost of living, not the stub alone: housing, property tax on a home you own, insurance and sales tax on spending. None of that changes take-home pay, but it decides whether the Texas advantage survives the month. Run the same salary in a taxed state below to see the paycheck gap on its own."],
 "example_title": "Worked example: $75,000 single in Texas",
 "example_note": "Federal taxable income is $75,000 less the $16,100 standard deduction, which is $58,900. Tax is $1,240 at 10% plus $5,100 at 12% plus $1,330 at 22%, a total of $7,670. FICA is $4,650 of Social Security and $1,087.50 of Medicare. With no state layer, take-home pay is $61,592.50, a keep rate of 82.1% before any benefit deductions.",
 "local_note": "No Texas city or county income tax is added, because there is no local wage tax to add. If you live in Texas and work remotely for an employer in a taxing state, withholding generally follows where you physically work, so Texas days should not be withheld for the employer's state; check your stub if they are.",
 "mistakes": [
  "Assuming nothing can be optimised without a state tax. A 6% 401(k) deferral on $75,000 still saves $990 of federal tax at the 22% marginal rate, and Section 125 premiums save federal tax plus 7.65% FICA on every dollar.",
  "Comparing Texas pay with a taxed state on salary alone. The paycheck gap is real, about $3,568 a year against Illinois at $75,000, but property tax, insurance and housing costs can return part of it. Compare the stub and the monthly bills together.",
  "Letting an out-of-state employer withhold for its state. Remote work performed in Texas is Texas work. If a stub shows another state's withholding for days you worked from Texas, ask payroll to correct the work location rather than waiting for a refund."],
 "faqs": [
  ("Does Texas have a state income tax?",
   "No. The Texas Constitution prohibits a tax on the net incomes of individuals, so there is no Texas income tax, no state withholding form and no city or county wage tax. Your paycheck deductions are federal income tax, Social Security, Medicare and any benefits you elect."),
  ("How much take-home pay is $75,000 in Texas?",
   "A single filer with no pre-tax deductions keeps $61,592.50 a year after $7,670 of federal tax and $5,737.50 of FICA. That is $5,132.71 a month or $2,368.94 every two weeks, a keep rate of 82.1%. Benefit premiums and retirement deferrals reduce it further."),
  ("Does a 401(k) still help in Texas?",
   "Yes, on federal tax. Pre-tax deferrals reduce federal taxable wages, saving tax at your marginal rate, though they do not reduce Social Security or Medicare. Health premiums and HSA contributions through payroll reduce federal tax and FICA, which makes them the stronger pre-tax lever here."),
  ("I work remotely from Texas for a company in a taxing state. Who withholds?",
   "Withholding generally follows where you physically perform the work, so days worked from Texas should not be withheld for the employer's state, and Texas has no tax to withhold instead. If your stub shows another state's tax, ask payroll to fix your work location."),
  ("What taxes replace income tax in Texas?",
   "Mainly property tax and sales tax, which are paid outside the paycheck. That is why a Texas offer should be compared on total monthly costs, including housing, property tax and insurance, rather than take-home pay alone. The paycheck advantage is real; whether it survives depends on those bills.")],
},
"florida": {
 "intro": "Florida has no personal income tax and no city wage tax, so a paycheck carries federal tax and FICA only. On $75,000 single that leaves $61,592.50 a year before benefits, the same as Texas, with no state withholding form or wage return.",
 "what": [
  "The Florida Department of Revenue is explicit: no personal income tax and no filing requirement for individuals, and no state versions of the federal 1040 or W-4. What remains is the federal stack: income tax after the standard deduction, Social Security at 6.2% to the $184,500 wage base, and Medicare at 1.45% plus the 0.9% additional tax above the threshold for your filing status.",
  "Pre-tax elections still change the stub. A traditional 401(k) deferral reduces federal taxable wages but not FICA wages. Health premiums and HSA contributions through a Section 125 cafeteria plan reduce both, saving 7.65% FICA on top of federal tax. The costs Florida shifts elsewhere, such as property tax, homeowners insurance and sales tax, never touch the paycheck, so compare a Florida offer on monthly living costs as well as net pay."],
 "example_title": "Worked example: $75,000 single in Florida",
 "example_note": "Taxable income is $58,900 after the $16,100 single standard deduction, giving federal tax of $7,670. Social Security is $4,650 and Medicare is $1,087.50. With no state layer, annual take-home pay is $61,592.50, which is $2,368.94 biweekly. Add a 6% 401(k) deferral and federal tax falls by $990 while $4,500 a year goes into the retirement account instead of the bank account.",
 "local_note": "No Florida city or county wage tax is added. Seasonal residents and remote workers should watch work location instead: wages for work physically performed in a taxing state can be withheld there even if you live in Florida, and Florida gives no home-state credit because it charges no tax.",
 "mistakes": [
  "Looking for a Florida withholding form. There isn't one. If payroll asks about state withholding for Florida work, the answer is that Florida has no personal income tax to withhold, and any state line on the stub needs explaining.",
  "Ignoring pre-tax elections because there is no state tax. Section 125 premiums and payroll HSA contributions still save federal tax plus 7.65% FICA. On $3,600 of annual premiums that is roughly $275 of FICA alone, before the federal saving.",
  "Judging a Florida move by net pay only. The paycheck matches Texas, but homeowners insurance, property tax and housing costs differ sharply by county. The stub tells you what arrives; the monthly bills tell you what the move is worth."],
 "faqs": [
  ("Does Florida have a state income tax?",
   "No. The Florida Department of Revenue states that Florida does not impose a personal income tax, so there are no filing requirements for individuals and no Florida forms similar to the federal 1040 or W-4. Only federal tax, FICA and elected benefits come out of wages."),
  ("How much is $75,000 after tax in Florida?",
   "A single filer with no pre-tax deductions keeps $61,592.50 a year: $75,000 less $7,670 of federal income tax and $5,737.50 of Social Security and Medicare. That is $5,132.71 monthly or $2,368.94 every two weeks, before health premiums or retirement deferrals."),
  ("Does a 401(k) reduce taxes in Florida?",
   "It reduces federal income tax, because pre-tax deferrals are excluded from federal taxable wages. It does not reduce Social Security or Medicare, and there is no Florida tax for it to reduce. Health premiums and HSA contributions through payroll reduce federal tax and FICA together."),
  ("I live in Florida and work remotely for a northern employer. Who withholds?",
   "Withholding generally follows where you physically work. Days worked from Florida should not be withheld for the employer's state, and Florida charges nothing instead. If your stub shows another state's tax for Florida workdays, ask payroll to correct your work location."),
  ("Why do Florida and Texas take-home pay match?",
   "Neither state taxes wages, so on the same salary, filing status and pre-tax elections the federal and FICA lines are identical and take-home pay matches to the cent. The difference between the states shows up in property tax, insurance and living costs, not in the paycheck.")],
},
"washington": {
 "intro": "Washington has no income tax on wages, but employees pay WA Cares at 0.58% of gross wages and a Paid Leave share of about 0.807%. On $75,000 those premiums total $1,040.37 a year, on top of federal tax and FICA.",
 "what": [
  "Washington has no individual income tax for 2026, so there is no state bracket, deduction or exemption to model. Instead two premiums come out of gross wages. WA Cares, the long-term care program, charges employees 0.58% with no wage cap; employers do not pay a share unless they choose to, and some workers hold exemptions. Paid Leave charges a total premium of 1.13% of wages up to the $184,500 Social Security cap in 2026, and the employee share is 71.43% of that premium, about 0.807% of wages.",
  "Together the two premiums take about 1.387% of pay below the cap, which is less than most state income taxes but far from nothing. Above $184,500 the Paid Leave premium stops while WA Cares keeps going on every dollar. Both toggles are in the calculator: switch WA Cares off if you hold an exemption, and switch Paid Leave off only if your employer pays your share for you."],
 "example_title": "Worked example: $75,000 in Seattle with both premiums",
 "example_note": "Federal tax is $7,670 and FICA is $5,737.50, exactly as in Texas. Washington then takes $435 of WA Cares premium, 0.58% of $75,000, and $605.37 of Paid Leave premium, about 0.807% of wages. Take-home pay is $60,552.13, which is $1,040.37 less than the same salary in Texas or Florida. Any estimate that shows Washington matching Texas has left the premiums out.",
 "local_note": "No Seattle or other Washington city income tax is added. The state lines to check on a stub are WA Cares and Paid Leave. If either is missing, confirm whether you are exempt or your employer is paying it, rather than assuming the estimate is wrong.",
 "mistakes": [
  "Treating Washington as a zero-deduction state. The premiums take about 1.387% of wages below the cap, $1,040.37 a year on $75,000. Budgeting from a Texas-style estimate overstates every biweekly check by about $40.",
  "Assuming WA Cares stops at the Social Security cap. It does not; the 0.58% premium applies to all gross wages with no cap. Paid Leave is the one that stops, at $184,500 of wages in 2026.",
  "Leaving both premiums on when exempt. Workers with a WA Cares exemption should switch that toggle off, which returns $435 a year at this salary. The reverse error, switching off premiums you actually pay, is the more common budgeting mistake."],
 "faqs": [
  ("Does Washington state have an income tax?",
   "Not on wages in 2026. The Washington Department of Revenue states that Washington does not currently have an individual income tax. What comes out instead is WA Cares at 0.58% of gross wages and the employee share of Paid Family and Medical Leave, about 0.807% of wages."),
  ("How much are WA Cares and Paid Leave premiums on $75,000?",
   "WA Cares is $435 a year, 0.58% of $75,000 with no wage cap. The Paid Leave employee share is about $605.37, which is 71.43% of the 1.13% total premium. Together they take $1,040.37 a year, about $40.01 from each biweekly paycheck."),
  ("Can I opt out of WA Cares?",
   "Some workers hold exemptions from WA Cares, for example certain out-of-state, military or visa-status workers, and earlier private long-term care policyholders who were approved. If you have an approved exemption, switch the WA Cares toggle off here. Without one, the 0.58% premium is mandatory."),
  ("Does a 401(k) reduce Washington premiums?",
   "The premiums are charged on gross wages, and official guidance does not treat 401(k) deferrals as reducing that base, so this calculator figures them on gross pay. A deferral still reduces federal income tax. It does not reduce Social Security, Medicare, WA Cares or Paid Leave."),
  ("Why is Washington take-home pay lower than Texas on the same salary?",
   "Neither state taxes wages, so federal tax and FICA match. Washington then deducts WA Cares and Paid Leave premiums, about 1.387% of wages below the cap. On $75,000 that is $1,040.37 a year, so Washington take-home pay is $60,552.13 against $61,592.50 in Texas.")],
},
})

STATE_CHECKS = {
"texas": "Check a Texas stub in this order: gross pay, federal withholding, Social Security, Medicare, then your elected benefits. A state withholding line for Texas work needs an explanation from payroll, because there is no Texas wage tax to collect. Compare the federal line only after entering the same W-4 choices here; Step 2 and Step 3 choices move that line more than any Texas rule can. Property tax, sales tax and insurance belong in the household budget, not in this paycheck estimate.",
"florida": "Check a Florida stub for federal withholding, Social Security, Medicare and elected benefits. There should be no Florida withholding line and no Florida W-4 behind it. If another state appears, first confirm the work location payroll has recorded, especially for remote or seasonal work. Then match the pre-tax fields: health premiums through a cafeteria plan reduce FICA wages, while a traditional 401(k) deferral leaves Social Security and Medicare wages unchanged.",
"ohio": "Check an Ohio stub for three separate layers: state tax, city tax and any school district tax. This estimate prices the state schedule and Columbus or a custom city rate, but it does not invent a school district rate for your address. Confirm whether city tax was figured on qualifying wages with 401(k) deferrals added back. A city line that falls when you raise your deferral is a payroll question worth asking.",
"illinois": "Check an Illinois stub by counting exemptions before judging the 4.95% line. Spouse and dependents each add $2,925 of exempt income until the adjusted gross income limit removes the allowance. Then confirm reciprocity if you live in Iowa, Kentucky, Michigan or Wisconsin and work in Illinois. Without Form IL-W-5-NR on file, Illinois withholding can continue even when your home state should tax the wages instead.",
"pennsylvania": "Check a Pennsylvania stub line by line: 3.07% state tax, local earned income or Philadelphia wage tax, the 0.07% unemployment contribution, and any local services tax. Philadelphia wage tax is figured on gross compensation, so 401(k), Section 125, HSA and FSA amounts do not shrink that city base in this calculator. Health FSA treatment for Pennsylvania state tax is not separately verified here, so leave it out of Other pre-tax for Pennsylvania.",
"michigan": "Check a Michigan stub for the state exemption count and the city layer. A joint return and each dependent add another $5,900 state exemption, and Detroit and Grand Rapids city exemptions are also per person in this calculator. Confirm whether city tax follows your home address, your work address, or both with a credit. Remote days can change the non-resident city base, so the work-location record matters.",
"minnesota": "Check a Minnesota stub for state withholding and the Paid Leave premium as separate lines. The premium shown here is the employee ceiling of 0.44% of wages to $185,000; your employer may deduct less. At high incomes, this calculator also reduces the standard deduction and phases out the dependent exemption. If your stub premium is lower than the estimate, switch the premium toggle off rather than changing salary to force a match.",
"utah": "Check a Utah stub by separating the flat 4.45% rate from the taxpayer credit. The credit depends on filing status, dependents and income, and it shrinks during the phaseout, so the effective Utah rate rises even though the statutory rate does not. Early withholding at the old pace can also differ from annual liability after the rate cut. Compare the year-to-date state line with an annual estimate before changing elections.",
"wisconsin": "Check a Wisconsin stub by working out the sliding standard deduction at your income, not by subtracting the maximum printed amount. Add $700 for each person on the return, then apply the bracket for your filing status. There is no Wisconsin city income tax or employee unemployment premium to find. If you live in Wisconsin and work in Illinois, confirm the reciprocity certificate so withholding goes to the right state.",
"washington": "Check a Washington stub for WA Cares and Paid Leave before calling the state layer zero. WA Cares is 0.58% of gross wages with no cap unless you hold an exemption. Paid Leave uses the employee share of the premium and stops at the wage cap. If one premium is missing, confirm exemption or employer payment in writing; if both are present, this estimate should track the stub closely.",
"new-mexico": "Check a New Mexico stub after the federal standard deduction, dependent deduction and low- and middle-income exemption have been applied. Those last two items are now included in this calculator for joint and head of household filers where the rules allow them. Other New Mexico credits still depend on household details not asked for here, so a qualifying family can owe less than this estimate. No city wage tax is added.",
}

STATE_CONTENT.update({
"virginia": {
 "intro": "Virginia taxes wages in four brackets from 2% to 5.75%, after an $8,750 single standard deduction and a $930 exemption per person. On $75,000 single, Virginia tax is $3,498.40 and take-home pay is $2,234.39 every two weeks, after federal tax and FICA.",
 "what": [
  "The brackets are narrow at the bottom. Taxable income pays 2% to $3,000, 3% to $5,000, 5% to $17,000 and 5.75% above that, so most full-time workers sit in the top bracket on the last slice of pay. The standard deduction is $8,750 single or head of household and $17,500 married filing jointly for 2026, and each person on the return adds a $930 exemption. Virginia has no separate head of household standard deduction amount.",
  "Virginia tax starts from federal adjusted gross income, so pre-tax 401(k) deferrals, Section 125 health premiums and payroll HSA contributions reduce Virginia wages as they reduce federal wages. There is no Virginia city or county income tax on wages and no employee unemployment or paid-leave premium to add. The stub lines are federal tax, Social Security, Medicare, Virginia tax and your own benefit elections."],
 "example_title": "Worked example: $75,000 single in Virginia",
 "example_note": "Taxable income is $75,000 minus the $8,750 standard deduction and one $930 exemption, leaving $65,320. The first $17,000 costs $720 through the lower brackets and the remaining $48,320 is taxed at 5.75%, giving $3,498.40 of Virginia tax. That is an effective state rate of about 4.66% of gross pay, even though the top bracket is 5.75%.",
 "local_note": "Virginia localities do not levy an income tax on wages, so there is no city selector to set. If you live in Virginia and work in Maryland, West Virginia or Washington, DC, reciprocity and credit rules decide which state withholds; this page prices Virginia tax on Virginia wages only.",
 "mistakes": [
  "Multiplying salary by 5.75%. The top rate applies only above $17,000 of taxable income, after the standard deduction and exemptions. At $75,000 the shortcut overstates Virginia tax by about $814 a year.",
  "Using the federal standard deduction. Virginia allows $8,750 single in 2026, far below the $16,100 federal amount. Copying the federal figure into a Virginia estimate understates state tax by roughly $422 at the top rate.",
  "Claiming one exemption on a joint return. Each spouse and each dependent adds $930, worth $53.48 of tax at 5.75%. Forgetting a spouse and two children overstates Virginia tax by about $160 a year."],
 "faqs": [
  ("What is the Virginia income tax rate for 2026?",
   "Virginia has four brackets: 2% on taxable income to $3,000, 3% to $5,000, 5% to $17,000 and 5.75% above $17,000. The same schedule applies to every filing status. Deductions and exemptions come off first, so your effective rate is lower than 5.75%."),
  ("What is the Virginia standard deduction in 2026?",
   "It is $8,750 for single and head of household filers and $17,500 for married couples filing jointly, provided you did not itemize on the federal return. Virginia requires the same choice as federal: itemize federally and you itemize on the Virginia return too."),
  ("How much is the Virginia personal exemption?",
   "Virginia allows $930 for yourself, $930 for a spouse on a joint return and $930 for each dependent claimed on the federal return. Extra exemptions apply at age 65 or over and for blindness; those are not included in this calculator."),
  ("Does a 401(k) reduce Virginia tax?",
   "Yes. Virginia taxable income starts from federal adjusted gross income, and pre-tax 401(k) deferrals are excluded from federal wages, so they are excluded from Virginia wages too. Section 125 health premiums and payroll HSA contributions get the same treatment on both returns."),
  ("Do Virginia cities tax paychecks?",
   "No. Virginia cities and counties do not levy an income tax on wages, so there is no local line to add to a Virginia stub. Commuters should still check reciprocity: living in Virginia and working in Maryland, West Virginia or DC changes which state withholds.")],
},
})
STATE_CHECKS["virginia"] = "Check a Virginia stub against three numbers: the $8,750 or $17,500 standard deduction, $930 for each exemption claimed on Form VA-4, and the 5.75% top bracket on taxable income over $17,000. Virginia withholding uses its own VA-4 exemptions rather than the federal W-4, so a federal change does not move the state line. If you commute into Maryland, West Virginia or DC, confirm which state payroll is withholding for before querying the amount."
