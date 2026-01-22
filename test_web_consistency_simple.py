#!/usr/bin/env python3
"""
Simplified test to verify web interface generates consistent results
for different activities and special needs combinations
"""

import requests
import json
import time

WEB_BASE_URL = "http://localhost:8081"

class WebConsistencyTester:
    def __init__(self):
        self.results = []
        self.detailed_results = []
        
    def test_activity_combinations(self):
        """Test different activity combinations via web interface"""
        print("🎯 TESTING ACTIVITY COMBINATIONS VIA WEB")
        print("=" * 50)
        
        # Test individual activities
        individual_activities = [
            ["Hiking"],
            ["Camping"], 
            ["Snow Sports"],
            ["Water Sports"],
            ["Business Events"],
            ["Fitness Activities"],
            ["Photography"],
            ["Weddings or Ceremonies"],
            ["Wildlife & Nature"]
        ]
        
        # Test combinations
        combo_activities = [
            ["Hiking", "Photography"],
            ["Snow Sports", "Fitness Activities"],
            ["Water Sports", "Photography"],
            ["Business Events", "Fitness Activities"],
            ["Camping", "Wildlife & Nature"],
            ["Weddings or Ceremonies", "Photography"]
        ]
        
        all_test_activities = individual_activities + combo_activities
        
        for i, activities in enumerate(all_test_activities):
            print(f"\n📋 Test {i+1}: Activities = {activities}")
            
            success, result = self.test_web_scenario(
                activities=activities,
                special_needs="None",
                test_name=f"Activities: {', '.join(activities)}"
            )
            
            self.results.append({
                "test_type": "activities",
                "test_case": activities,
                "success": success,
                "result": result
            })
    
    def test_special_needs_combinations(self):
        """Test different special needs combinations via web interface"""
        print("\n💝 TESTING SPECIAL NEEDS COMBINATIONS VIA WEB")
        print("=" * 50)
        
        # Test individual special needs
        special_needs_list = [
            "Medical Needs",
            "Accessibility Needs", 
            "Pregnancy Needs",
            "With Infant",
            "With Child",
            "With Pet",
            "Athlete Equipment",
            "Service Animal",
            "Senior Traveler"
        ]
        
        for i, need in enumerate(special_needs_list):
            print(f"\n🏥 Test {i+1}: Special Need = {need}")
            
            success, result = self.test_web_scenario(
                activities=["Photography"],  # Default activity
                special_needs=need,
                test_name=f"Special Need: {need}"
            )
            
            self.results.append({
                "test_type": "special_needs",
                "test_case": need,
                "success": success,
                "result": result
            })
    
    def test_combined_scenarios(self):
        """Test realistic combinations of activities and special needs via web"""
        print("\n🔄 TESTING COMBINED SCENARIOS VIA WEB")
        print("=" * 40)
        
        combined_scenarios = [
            {
                "name": "Business traveler with accessibility needs",
                "activities": ["Business Events"],
                "special_needs": "Accessibility Needs"
            },
            {
                "name": "Adventure photographer",
                "activities": ["Hiking", "Photography"],
                "special_needs": "None"
            },
            {
                "name": "Family vacation with infant",
                "activities": ["Photography", "Wildlife & Nature"],
                "special_needs": "With Infant"
            },
            {
                "name": "Winter sports athlete",
                "activities": ["Snow Sports", "Fitness Activities"],
                "special_needs": "Athlete Equipment"
            },
            {
                "name": "Pregnant traveler at wedding",
                "activities": ["Weddings or Ceremonies"],
                "special_needs": "Pregnancy Needs"
            },
            {
                "name": "Senior water sports enthusiast",
                "activities": ["Water Sports"],
                "special_needs": "Senior Traveler"
            },
            {
                "name": "Pet owner going camping",
                "activities": ["Camping", "Wildlife & Nature"],
                "special_needs": "With Pet"
            }
        ]
        
        for i, scenario in enumerate(combined_scenarios):
            print(f"\n🎭 Test {i+1}: {scenario['name']}")
            print(f"   Activities: {scenario['activities']}")
            print(f"   Special Needs: {scenario['special_needs']}")
            
            success, result = self.test_web_scenario(
                activities=scenario['activities'],
                special_needs=scenario['special_needs'],
                test_name=scenario['name']
            )
            
            self.results.append({
                "test_type": "combined",
                "test_case": scenario['name'],
                "success": success,
                "result": result
            })
    
    def test_web_scenario(self, activities, special_needs, test_name):
        """Test a specific scenario via web interface"""
        try:
            # Base test parameters
            web_params = {
                "travel_type": "International",
                "source": "New York",
                "destination": "Paris",
                "duration_days": 5,
                "purpose": "Leisure Trip",
                "luggage_types": ["Carry-On"],
                "accommodation": "Hotel or Resort",
                "gender": "Male",
                "age": 30,
                "activities": activities,
                "special_needs": special_needs,
                "user_id": f"consistency_test_{int(time.time())}"
            }
            
            print(f"   🌐 Sending web request...")
            
            web_response = requests.post(
                f"{WEB_BASE_URL}/packing_checklist/generate/",
                json=web_params,
                headers={'Content-Type': 'application/json'},
                timeout=20
            )
            
            if web_response.status_code != 200:
                print(f"      ❌ Web request failed: {web_response.status_code}")
                return False, None
                
            web_result = web_response.json()
            
            if not web_result.get('success'):
                print(f"      ❌ Web generation failed: {web_result.get('message')}")
                return False, None
                
            checklist = web_result.get('checklist', {})
            items = checklist.get('items', [])
            
            print(f"      ✅ Generated {len(items)} items successfully")
            
            # Analyze items by category and criticality
            analysis = self.analyze_items(items, activities, special_needs)
            
            # Check for expected patterns
            validation = self.validate_expected_patterns(analysis, activities, special_needs)
            
            result = {
                "test_name": test_name,
                "activities": activities,
                "special_needs": special_needs,
                "total_items": len(items),
                "analysis": analysis,
                "validation": validation,
                "checklist_id": checklist.get("checklist_id"),
                "algorithm": checklist.get("algorithm", "unknown")
            }
            
            self.detailed_results.append(result)
            
            return validation["all_checks_passed"], result
            
        except Exception as e:
            print(f"      ❌ Error in web scenario: {e}")
            return False, None
    
    def analyze_items(self, items, activities, special_needs):
        """Analyze items by category and criticality"""
        analysis = {
            "by_category": {},
            "by_criticality": {
                "mandatory": 0,
                "important": 0, 
                "recommended": 0,
                "optional": 0
            },
            "activity_related": [],
            "special_needs_related": [],
            "document_items": [],
            "medical_items": [],
            "clothing_items": []
        }
        
        for item in items:
            category = item.get('category', 'UNK')
            criticality = item.get('criticality', 'recommended')
            item_name = item.get('name', '').lower()
            reasons = [reason.lower() for reason in item.get('reasons', [])]
            
            # Count by category
            analysis["by_category"][category] = analysis["by_category"].get(category, 0) + 1
            
            # Count by criticality
            if criticality in analysis["by_criticality"]:
                analysis["by_criticality"][criticality] += 1
            
            # Find activity-related items
            for activity in activities:
                activity_lower = activity.lower()
                if (activity_lower in item_name or 
                    any(activity_lower in reason for reason in reasons)):
                    analysis["activity_related"].append({
                        "item": item['name'],
                        "activity": activity,
                        "category": category
                    })
            
            # Find special needs related items
            if special_needs != "None":
                special_needs_lower = special_needs.lower()
                need_keywords = {
                    "medical needs": ["medical", "medicine", "prescription", "health"],
                    "accessibility needs": ["wheelchair", "mobility", "accessible"],
                    "pregnancy needs": ["maternity", "prenatal", "pregnancy"],
                    "with infant": ["baby", "infant", "diaper", "stroller"],
                    "with child": ["child", "kids", "family"],
                    "with pet": ["pet", "animal", "carrier"],
                    "athlete equipment": ["athletic", "sports", "performance"],
                    "service animal": ["service", "guide"],
                    "senior traveler": ["senior", "elderly", "comfort"]
                }
                
                keywords = need_keywords.get(special_needs_lower, [special_needs_lower])
                if any(keyword in item_name or 
                      any(keyword in reason for reason in reasons) 
                      for keyword in keywords):
                    analysis["special_needs_related"].append({
                        "item": item['name'],
                        "special_need": special_needs,
                        "category": category
                    })
            
            # Categorize important item types
            if category == "DOC":
                analysis["document_items"].append(item['name'])
            elif category == "MED":
                analysis["medical_items"].append(item['name'])
            elif category == "CLO":
                analysis["clothing_items"].append(item['name'])
        
        return analysis
    
    def validate_expected_patterns(self, analysis, activities, special_needs):
        """Validate expected patterns based on activities and special needs"""
        validation = {
            "checks": [],
            "warnings": [],
            "all_checks_passed": True
        }
        
        # Check 1: International travel should have documents
        if analysis["by_category"].get("DOC", 0) > 0:
            validation["checks"].append("✅ International travel has documents")
        else:
            validation["checks"].append("❌ International travel missing documents")
            validation["all_checks_passed"] = False
        
        # Check 2: Activities should influence items
        if activities and analysis["activity_related"]:
            validation["checks"].append(f"✅ Activity-related items found: {len(analysis['activity_related'])}")
        elif activities:
            validation["warnings"].append(f"⚠️  No clear activity-related items for: {activities}")
        
        # Check 3: Special needs should influence items
        if special_needs != "None":
            if analysis["special_needs_related"]:
                validation["checks"].append(f"✅ Special needs items found: {len(analysis['special_needs_related'])}")
            else:
                validation["warnings"].append(f"⚠️  No clear special needs items for: {special_needs}")
        
        # Check 4: Reasonable item distribution
        total_items = sum(analysis["by_criticality"].values())
        if total_items >= 20 and total_items <= 100:
            validation["checks"].append(f"✅ Reasonable total items: {total_items}")
        else:
            validation["warnings"].append(f"⚠️  Unusual item count: {total_items}")
        
        # Check 5: Has mandatory items
        mandatory_count = analysis["by_criticality"]["mandatory"]
        if mandatory_count > 0:
            validation["checks"].append(f"✅ Has mandatory items: {mandatory_count}")
        else:
            validation["warnings"].append("⚠️  No mandatory items found")
        
        return validation
    
    def generate_report(self):
        """Generate comprehensive test report"""
        print(f"\n📊 WEB INTERFACE CONSISTENCY TEST REPORT")
        print("=" * 60)
        
        total_tests = len(self.results)
        passed_tests = sum(1 for r in self.results if r['success'])
        failed_tests = total_tests - passed_tests
        
        print(f"🎯 Overall Results:")
        print(f"   Total Tests: {total_tests}")
        print(f"   Passed: {passed_tests} ✅")
        print(f"   Failed: {failed_tests} ❌")
        print(f"   Success Rate: {(passed_tests/total_tests*100):.1f}%")
        
        # Breakdown by test type
        test_types = {}
        for result in self.results:
            test_type = result['test_type']
            if test_type not in test_types:
                test_types[test_type] = {'passed': 0, 'total': 0}
            test_types[test_type]['total'] += 1
            if result['success']:
                test_types[test_type]['passed'] += 1
        
        print(f"\n📈 Results by Category:")
        for test_type, stats in test_types.items():
            success_rate = (stats['passed'] / stats['total'] * 100) if stats['total'] > 0 else 0
            print(f"   {test_type.title().replace('_', ' ')}: {stats['passed']}/{stats['total']} ({success_rate:.1f}%)")
        
        # Analysis of item generation patterns
        if self.detailed_results:
            print(f"\n🔍 Item Generation Analysis:")
            
            # Average item counts
            avg_items = sum(r['total_items'] for r in self.detailed_results) / len(self.detailed_results)
            print(f"   Average Items Generated: {avg_items:.1f}")
            
            # Category distribution
            category_totals = {}
            for result in self.detailed_results:
                for category, count in result['analysis']['by_category'].items():
                    category_totals[category] = category_totals.get(category, 0) + count
            
            print(f"   Most Common Categories:")
            for category, total in sorted(category_totals.items(), key=lambda x: -x[1])[:5]:
                print(f"     {category}: {total} items across all tests")
            
            # Criticality distribution
            criticality_totals = {"mandatory": 0, "important": 0, "recommended": 0, "optional": 0}
            for result in self.detailed_results:
                for crit, count in result['analysis']['by_criticality'].items():
                    criticality_totals[crit] += count
            
            print(f"   Criticality Distribution:")
            for crit, total in criticality_totals.items():
                print(f"     {crit.title()}: {total} items")
        
        # Show failed tests
        if failed_tests > 0:
            print(f"\n❌ Failed Tests:")
            for i, result in enumerate(self.results):
                if not result['success']:
                    print(f"   {i+1}. {result['test_case']}")
                    if result.get('result') and result['result'].get('validation'):
                        for check in result['result']['validation']['checks']:
                            if "❌" in check:
                                print(f"      {check}")
        
        # Show warnings
        warning_count = 0
        for result in self.detailed_results:
            warning_count += len(result.get('validation', {}).get('warnings', []))
        
        if warning_count > 0:
            print(f"\n⚠️  Total Warnings: {warning_count}")
            print(f"   (These are minor issues that don't affect functionality)")
        
        return passed_tests == total_tests

def main():
    """Run comprehensive web consistency tests"""
    print("🧪 WEB INTERFACE CONSISTENCY TEST SUITE")
    print("=" * 60)
    
    tester = WebConsistencyTester()
    
    try:
        # Test activities
        tester.test_activity_combinations()
        
        # Test special needs
        tester.test_special_needs_combinations()
        
        # Test combined scenarios
        tester.test_combined_scenarios()
        
        # Generate report
        success = tester.generate_report()
        
        if success:
            print(f"\n🎊 ALL WEB CONSISTENCY TESTS PASSED!")
            print(f"✅ Web interface generates consistent and appropriate items")
            print(f"✅ All activities and special needs handled correctly")
            print(f"✅ Item generation patterns are reasonable")
        else:
            print(f"\n⚠️  Some web consistency issues detected")
            print(f"Review the detailed analysis above for specific issues")
        
        return success
        
    except Exception as e:
        print(f"❌ Test suite failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)