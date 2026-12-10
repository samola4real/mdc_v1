import React from 'react';
import { Card } from 'primereact/card';
import DemoRoleGuard from '@/components/mdc/DemoRoleGuard';
import LocalDemoProvider from '@/components/mdc/LocalDemoProvider';
import { localDemoUi } from '@/services/mdc/localDemoMode';
import StandardProviderAccess from '@/components/mdc/StandardProviderAccess';

const ProviderDemo = () => {
    return (
        <div className="flex flex-column gap-4">
            <Card>
                <div className="text-sm text-600 mb-2">MaaS Dynamic Catalogue</div>
                <h1 className="mt-0 mb-0 text-900">Provider Area</h1>
                <p className="text-600 line-height-3 mb-0 mt-2">
                    {localDemoUi ? 'Register providers and manage their manufacturing offerings.' : 'Review your provider access and prepare a manufacturing capability draft.'}
                </p>
            </Card>
            <DemoRoleGuard allowedRoles={['provider', 'admin']} pageLabel="Provider or Admin">
                {localDemoUi ? <LocalDemoProvider /> : <StandardProviderAccess />}
            </DemoRoleGuard>
        </div>
    );
};

export default ProviderDemo;
